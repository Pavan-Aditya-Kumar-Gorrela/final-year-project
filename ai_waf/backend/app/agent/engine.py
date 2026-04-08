"""
Agentic Decision Engine
-----------------------
Orchestrates the full WAF pipeline:
  1. IP Reputation / Blacklist check
  2. 25-feature UNSW-NB15 extraction from live HTTP data
  3. Keras MLP prediction
  4. Agentic reinforcement scoring
  5. SHAP explainability for blocked/monitored requests
  6. Persist logs + broadcast WebSocket alerts
"""
import json
import logging
import time
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ..models.domain import RequestLog, IPReputation, Explanation
from ..ml_model.feature_extractor import FeatureExtractor
from ..ml_model.model import MLPEngine
from ..ml_model.explainer import ExplanationEngine

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Singletons — loaded once at startup
# ---------------------------------------------------------------------------
_ml_engine: MLPEngine | None = None
_xai_engine: ExplanationEngine | None = None


def get_ml_engine() -> MLPEngine:
    global _ml_engine
    if _ml_engine is None:
        _ml_engine = MLPEngine()
    return _ml_engine


def get_xai_engine() -> ExplanationEngine:
    global _xai_engine
    if _xai_engine is None:
        ml = get_ml_engine()
        _xai_engine = ExplanationEngine(keras_model=ml.model)
    return _xai_engine


# ---------------------------------------------------------------------------
# Decision thresholds (can be tuned)
# ---------------------------------------------------------------------------
BLOCK_THRESHOLD = 0.80
MONITOR_THRESHOLD = 0.65
SCORE_PENALTY_MULTIPLIER = 20.0
AUTO_BLOCK_SCORE = 40.0
AUTO_BLOCK_ATTACKS = 5


class AgenticDecisionEngine:
    """
    Stateless agentic engine.  Each `evaluate_request` call is independent
    so it can be used safely in async middleware.
    """

    async def evaluate_request(
        self,
        db: AsyncSession,
        ip_address: str,
        method: str,
        path: str,
        headers: str,
        body_length: int,
        scheme: str = "https",
    ) -> dict:
        """
        Returns a dict with keys:
          - action:       str  "ALLOW" | "MONITOR" | "BLOCK"
          - log:          RequestLog ORM object (or None on IP blacklist shortcut)
          - is_malicious: bool
          - explanation:  dict | None  (only for MONITOR/BLOCK)
        """
        # ── 1. IP Reputation check ──────────────────────────────────────────
        result = await db.execute(
            select(IPReputation).where(IPReputation.ip_address == ip_address)
        )
        ip_rep = result.scalars().first()

        if ip_rep is None:
            ip_rep = IPReputation(ip_address=ip_address, score=100.0)
            db.add(ip_rep)
            await db.commit()
            await db.refresh(ip_rep)

        if ip_rep.is_blocked:
            logger.info("BLOCK (blacklisted): %s", ip_address)
            return {"action": "BLOCK", "reason": "IP Blacklisted", "log": None,
                    "is_malicious": True, "explanation": None}

        # ── 2. Feature extraction (25-feature UNSW-NB15 vector) ─────────────
        request_data = {
            "ip_address": ip_address,
            "body_length": body_length,
            "path": path,
            "scheme": scheme,
            "timestamp": time.time(),
        }
        features = FeatureExtractor.extract(request_data)

        # ── 3. ML Prediction ────────────────────────────────────────────────
        ml = get_ml_engine()
        is_malicious, confidence, attack_type = ml.predict(features)

        # ── 4. Agentic decision logic ────────────────────────────────────────
        action = "ALLOW"

        if is_malicious:
            if confidence >= BLOCK_THRESHOLD:
                action = "BLOCK"
            else:
                action = "MONITOR"

            # Penalise IP reputation score
            penalty = confidence * SCORE_PENALTY_MULTIPLIER
            ip_rep.score = max(0.0, ip_rep.score - penalty)
            ip_rep.total_attacks += 1
            ip_rep.last_attack_time = datetime.now(timezone.utc)

            # Auto-blacklist when threshold crossed
            if ip_rep.score < AUTO_BLOCK_SCORE or ip_rep.total_attacks >= AUTO_BLOCK_ATTACKS:
                ip_rep.is_blocked = True
                action = "BLOCK"

            db.add(ip_rep)

        # ── 5. Persist request log ───────────────────────────────────────────
        req_log = RequestLog(
            ip_address=ip_address,
            method=method,
            path=path,
            headers=headers,
            body_length=body_length,
            is_malicious=is_malicious,
            attack_type=attack_type if is_malicious else None,
            confidence=confidence,
            action_taken=action,
        )
        db.add(req_log)
        await db.commit()
        await db.refresh(req_log)

        # ── 6. SHAP Explanation (BLOCK or MONITOR only) ──────────────────────
        explanation_payload = None
        if is_malicious:
            xai = get_xai_engine()
            importance, summary = xai.explain(features)

            explanation_payload = {
                "feature_importance": importance,
                "summary": summary,
            }

            exp_record = Explanation(
                request_log_id=req_log.id,
                feature_importance=json.dumps(importance),
                summary=summary,
            )
            db.add(exp_record)
            await db.commit()

            # ── 7. Broadcast real-time WebSocket alert ───────────────────────
            try:
                from ..api.ws import manager
                alert = {
                    "type": "ATTACK_ALERT",
                    "ip": ip_address,
                    "attack_type": attack_type,
                    "action": action,
                    "confidence": round(confidence * 100, 2),
                    "summary": summary,
                    "top_features": dict(list(importance.items())[:5]),
                }
                await manager.broadcast(json.dumps(alert))
            except Exception as exc:
                logger.warning("WebSocket broadcast failed: %s", exc)

        logger.info(
            "%s %s %s → %s (conf=%.2f, malicious=%s)",
            method, path, ip_address, action, confidence, is_malicious,
        )

        return {
            "action": action,
            "log": req_log,
            "is_malicious": is_malicious,
            "confidence": confidence,
            "attack_type": attack_type if is_malicious else "Normal",
            "explanation": explanation_payload,
        }
