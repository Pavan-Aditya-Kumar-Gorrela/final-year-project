"""
WAF Proxy Middleware
--------------------
Intercepts every non-API request, runs the Agentic Decision Engine, then
either blocks the request or proxies it transparently to the real target
server at https://my-product-store-ui.onrender.com.
"""
import logging
import httpx

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse, Response

from sqlalchemy import select
from ..db.session import AsyncSessionLocal
from ..models.domain import SystemSetting
from .engine import AgenticDecisionEngine

logger = logging.getLogger(__name__)

# Default fallback if DB fetch fails
DEFAULT_TARGET = "https://my-product-store-ui.onrender.com"

# Hop-by-hop headers that must not be forwarded
HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade",
    "content-encoding",  # upstream may compress differently
}

decision_engine = AgenticDecisionEngine()


class WAFProxyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Determine target server dynamically
        async with AsyncSessionLocal() as db:
            result = await db.execute(select(SystemSetting).where(SystemSetting.key == "target_url"))
            setting = result.scalars().first()
            target_server = setting.value if setting else DEFAULT_TARGET

        # ── Pass-through: internal API & health routes ──────────────────────
        if path.startswith("/api/v1") or path == "/" or path.startswith("/docs") or path.startswith("/openapi"):
            return await call_next(request)

        # ── Extract request metadata ────────────────────────────────────────
        ip_address = (
            request.headers.get("x-real-ip")
            or request.headers.get("x-forwarded-for", "").split(",")[0].strip()
            or (request.client.host if request.client else "127.0.0.1")
        )
        method = request.method
        scheme = request.url.scheme
        headers_dict = dict(request.headers)

        # Read body once (needed for feature extraction & proxying)
        try:
            body = await request.body()
        except Exception:
            body = b""

        body_length = len(body)
        headers_str = str(headers_dict)

        # ── Run Agentic Decision Engine ─────────────────────────────────────
        async with AsyncSessionLocal() as db:
            result = await decision_engine.evaluate_request(
                db=db,
                ip_address=ip_address,
                method=method,
                path=path,
                headers=headers_str,
                body_length=body_length,
                scheme=scheme,
            )

        action = result.get("action", "ALLOW")

        # ── BLOCK ───────────────────────────────────────────────────────────
        if action == "BLOCK":
            explanation = result.get("explanation") or {}
            return JSONResponse(
                {
                    "detail": "Blocked by AI Agentic WAF",
                    "action": "BLOCK",
                    "attack_type": result.get("attack_type", "Unknown"),
                    "confidence": round(result.get("confidence", 0) * 100, 2),
                    "xai_summary": explanation.get("summary", ""),
                    "top_features": dict(
                        list(explanation.get("feature_importance", {}).items())[:5]
                    ),
                },
                status_code=403,
            )

        # ── MONITOR: allow but log (engine already persisted it) ─────────────
        # Fall through to proxy

        # ── Proxy to real target server ─────────────────────────────────────
        # Build forwarding headers (strip hop-by-hop, rewrite host)
        forward_headers = {
            k: v
            for k, v in headers_dict.items()
            if k.lower() not in HOP_BY_HOP and k.lower() != "host"
        }
        # Preserve client IP info for the upstream
        forward_headers["x-forwarded-for"] = ip_address
        forward_headers["x-real-ip"] = ip_address

        try:
            async with httpx.AsyncClient(
                verify=True, timeout=20.0, follow_redirects=True
            ) as client:
                upstream_resp = await client.request(
                    method=method,
                    url=f"{target_server}{path}",
                    content=body,
                    headers=forward_headers,
                    params=dict(request.query_params),
                )

            # Strip hop-by-hop from upstream response headers
            resp_headers = {
                k: v
                for k, v in upstream_resp.headers.items()
                if k.lower() not in HOP_BY_HOP
            }

            # Inject WAF action header (visible in DevTools for demo purposes)
            resp_headers["x-waf-action"] = action
            resp_headers["x-waf-confidence"] = str(round(result.get("confidence", 0) * 100, 2))

            return StreamingResponse(
                content=upstream_resp.aiter_bytes(),
                status_code=upstream_resp.status_code,
                headers=resp_headers,
                media_type=upstream_resp.headers.get("content-type"),
            )

        except httpx.TimeoutException:
            logger.error("Upstream timeout for %s %s", method, path)
            return Response("Gateway Timeout — upstream server did not respond.", status_code=504)
        except Exception as exc:
            logger.error("Proxy error for %s %s: %s", method, path, exc)
            return Response(
                f"Bad Gateway — could not reach target server: {exc}", status_code=502
            )
