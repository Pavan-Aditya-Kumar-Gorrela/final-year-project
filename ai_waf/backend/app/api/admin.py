"""
Admin API Routes
----------------
Endpoints for the dashboard frontend to consume real data.
All dummy data is removed — every response is from the live database.
"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc
from ..db.session import get_db
from ..models.domain import RequestLog, IPReputation, Explanation, SystemSetting

router = APIRouter()

# ─── System Settings ─────────────────────────────────────────────────────────

@router.get("/settings/target-url")
async def get_target_url(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == "target_url"))
    setting = result.scalars().first()
    return {"target_url": setting.value if setting else "https://my-product-store-ui.onrender.com"}

@router.post("/settings/target-url")
async def update_target_url(data: dict, db: AsyncSession = Depends(get_db)):
    url = data.get("target_url")
    if not url:
        raise HTTPException(status_code=400, detail="target_url is required")
        
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == "target_url"))
    setting = result.scalars().first()
    if setting:
        setting.value = url
    else:
        setting = SystemSetting(key="target_url", value=url)
        db.add(setting)
    await db.commit()
    return {"status": "success", "message": f"Target server updated to {url}"}


# ─── Stats ──────────────────────────────────────────────────────────────────

@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """
    Returns aggregate WAF statistics for the dashboard.
    """
    total_req = (await db.execute(select(func.count(RequestLog.id)))).scalar() or 0
    blocked_req = (await db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.action_taken == "BLOCK")
    )).scalar() or 0
    monitored_req = (await db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.action_taken == "MONITOR")
    )).scalar() or 0
    allowed_req = (await db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.action_taken == "ALLOW")
    )).scalar() or 0

    # Attack type breakdown for pie chart
    attack_rows = await db.execute(
        select(RequestLog.attack_type, func.count(RequestLog.id).label("count"))
        .where(RequestLog.is_malicious == True)
        .group_by(RequestLog.attack_type)
    )
    attack_distribution = [
        {"name": row.attack_type or "Unknown", "value": row.count}
        for row in attack_rows.all()
    ]

    # Blocked IPs count
    blocked_ips = (await db.execute(
        select(func.count(IPReputation.id)).where(IPReputation.is_blocked == True)
    )).scalar() or 0

    return {
        "total_requests": total_req,
        "blocked_requests": blocked_req,
        "monitored_requests": monitored_req,
        "allowed_requests": allowed_req,
        "blocked_ips": blocked_ips,
        "attack_distribution": attack_distribution,
    }


# ─── Traffic over time (hourly buckets, last 24 h) ──────────────────────────

@router.get("/stats/timeline")
async def get_timeline(db: AsyncSession = Depends(get_db)):
    """
    Hourly request + blocked counts for the last 24 h. 
    Calculated in Python to stay DB-agnostic (Postgres vs SQLite).
    """
    from datetime import datetime, timezone, timedelta
    
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=24)
    
    # 1. Fetch raw logs from the last 24h
    result = await db.execute(
        select(RequestLog.timestamp, RequestLog.action_taken)
        .where(RequestLog.timestamp >= cutoff)
        .order_by(RequestLog.timestamp.asc())
    )
    logs = result.all()
    
    # 2. Group into buckets by hour
    buckets = {}
    
    # Pre-fill all 24 buckets with zeros
    for i in range(25):
        t = (now - timedelta(hours=24-i)).strftime("%H:00")
        buckets[t] = {"time": t, "requests": 0, "blocked": 0}
        
    for log in logs:
        # Convert UTC timestamp to hour string
        h = log.timestamp.strftime("%H:00")
        if h in buckets:
            buckets[h]["requests"] += 1
            if log.action_taken == "BLOCK":
                buckets[h]["blocked"] += 1
                
    return sorted(buckets.values(), key=lambda x: x["time"])


# ─── Request Logs ────────────────────────────────────────────────────────────

@router.get("/logs")
async def get_logs(limit: int = 100, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(RequestLog).order_by(desc(RequestLog.timestamp)).limit(limit)
    )
    logs = result.scalars().all()
    return [
        {
            "id": log.id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
            "ip_address": log.ip_address,
            "method": log.method,
            "path": log.path,
            "body_length": log.body_length,
            "is_malicious": log.is_malicious,
            "attack_type": log.attack_type,
            "confidence": log.confidence,
            "action_taken": log.action_taken,
        }
        for log in logs
    ]


# ─── IP Reputation ───────────────────────────────────────────────────────────

@router.get("/reputation")
async def get_reputation(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IPReputation).order_by(IPReputation.score.asc())
    )
    ips = result.scalars().all()
    return [
        {
            "id": ip.id,
            "ip_address": ip.ip_address,
            "score": ip.score,
            "is_blocked": ip.is_blocked,
            "total_attacks": ip.total_attacks,
            "last_attack_time": ip.last_attack_time.isoformat() if ip.last_attack_time else None,
        }
        for ip in ips
    ]


@router.post("/reputation/unblock/{ip_address}")
async def unblock_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IPReputation).where(IPReputation.ip_address == ip_address)
    )
    rep = result.scalars().first()
    if rep is None:
        raise HTTPException(status_code=404, detail="IP not found")
    rep.is_blocked = False
    rep.score = 100.0
    rep.total_attacks = 0
    await db.commit()
    return {"status": "success", "message": f"IP {ip_address} unblocked and trust restored"}


@router.post("/reputation/block/{ip_address}")
async def manual_block_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(IPReputation).where(IPReputation.ip_address == ip_address)
    )
    rep = result.scalars().first()
    if rep is None:
        rep = IPReputation(ip_address=ip_address, score=0.0, is_blocked=True)
        db.add(rep)
    else:
        rep.is_blocked = True
        rep.score = 0.0
    await db.commit()
    return {"status": "success", "message": f"IP {ip_address} manually blocked"}


# ─── SHAP Explanations ───────────────────────────────────────────────────────

@router.get("/explanations")
async def get_explanations(limit: int = 50, db: AsyncSession = Depends(get_db)):
    """
    Returns SHAP explanations for the most recent blocked/monitored requests.
    """
    result = await db.execute(
        select(Explanation, RequestLog)
        .join(RequestLog, Explanation.request_log_id == RequestLog.id)
        .order_by(desc(Explanation.id))
        .limit(limit)
    )

    rows = result.all()
    explanations = []
    for exp, log in rows:
        try:
            fi = json.loads(exp.feature_importance)
        except Exception:
            fi = {}
        explanations.append({
            "id": exp.id,
            "request_log_id": log.id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
            "ip_address": log.ip_address,
            "method": log.method,
            "path": log.path,
            "attack_type": log.attack_type,
            "confidence": log.confidence,
            "action_taken": log.action_taken,
            "feature_importance": fi,
            "summary": exp.summary,
        })
    return explanations


@router.get("/explanations/ip/{ip_address}")
async def get_explanations_for_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    """
    Returns all SHAP explanations for a specific IP address (blocked or monitored).
    """
    result = await db.execute(
        select(Explanation, RequestLog)
        .join(RequestLog, Explanation.request_log_id == RequestLog.id)
        .where(RequestLog.ip_address == ip_address)
        .order_by(desc(Explanation.id))
    )
    rows = result.all()

    if not rows:
        raise HTTPException(
            status_code=404,
            detail=f"No SHAP explanations found for IP {ip_address}"
        )

    explanations = []
    for exp, log in rows:
        try:
            fi = json.loads(exp.feature_importance)
        except Exception:
            fi = {}
        explanations.append({
            "id": exp.id,
            "request_log_id": log.id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
            "attack_type": log.attack_type,
            "confidence": log.confidence,
            "action_taken": log.action_taken,
            "feature_importance": fi,
            "summary": exp.summary,
        })
    return {"ip_address": ip_address, "explanations": explanations}
