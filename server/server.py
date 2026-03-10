from fastapi import FastAPI, Request, Response
import httpx
import sqlite3
import numpy as np
from model_inference import predict_attack
from feature_mapper import build_feature_vector
from decision import decide
from fastapi.responses import StreamingResponse

app = FastAPI()

TARGET_SERVER = "https://my-product-store-ui.onrender.com"

def is_blacklisted(ip):
    conn = sqlite3.connect("ai_waf.db")
    cur = conn.cursor()

    cur.execute("SELECT is_blacklisted FROM ip_reputation WHERE ip=?", (ip,))
    row = cur.fetchone()

    if row is None:
        # First time seeing this IP → register it
        cur.execute("INSERT INTO ip_reputation (ip) VALUES (?)", (ip,))
        conn.commit()
        conn.close()
        return False

    conn.close()
    return row[0] == 1

def log_request(ip, action, confidence):
    conn = sqlite3.connect("ai_waf.db")
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO request_logs(ip, action, confidence) VALUES(?,?,?)",
        (ip, action, confidence)
    )

    conn.commit()
    conn.close()

def update_attack_stats(attack_type):
    conn = sqlite3.connect("ai_waf.db")
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO attack_stats(attack_type, count)
        VALUES(?, 1)
        ON CONFLICT(attack_type)
        DO UPDATE SET count = count + 1
    """, (attack_type,))

    conn.commit()
    conn.close()

@app.api_route("/{path:path}", methods=["GET","POST","PUT","DELETE"])
async def proxy(request: Request, path: str):

    ip = request.client.host

    if is_blacklisted(ip):
        return Response("Blocked (Blacklisted)", status_code=403)

    body = await request.body()

    # Convert HTTP → UNSW Features
    features = build_feature_vector(request, body)

    confidence, attack_type = predict_attack(features)

    action = decide(ip, confidence)

    log_request(ip, action, confidence)
    update_attack_stats(attack_type)

    if action == "BLOCK":
        return Response("Blocked by AI", status_code=403)
    if features[0][8] > 20:  # rate feature index
        return Response("Rate Limit Exceeded", status_code=429)



    async with httpx.AsyncClient(verify=True, timeout=20.0, follow_redirects=True) as client:
        upstream = await client.request(
            request.method,
            f"{TARGET_SERVER}/{path}",
            content=body,
            headers={
                key: value
                for key, value in request.headers.items()
                if key.lower() not in ["host", "content-length"]
            }
        )

    # ---- IMPORTANT: preserve original headers ----
    headers = dict(upstream.headers)

    # Remove hop-by-hop headers (required for proxies)
    headers.pop("content-length", None)
    headers.pop("transfer-encoding", None)
    headers.pop("connection", None)
    headers.pop("content-encoding", None)

    return StreamingResponse(
        upstream.aiter_bytes(),
        status_code=upstream.status_code,
        headers=headers,
        media_type=upstream.headers.get("content-type")
    )


@app.get("/admin/stats")
def stats():
    conn = sqlite3.connect("ai_waf.db")
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM request_logs")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM ip_reputation WHERE is_blacklisted=1")
    blocked = cur.fetchone()[0]

    cur.execute("SELECT attack_type, count FROM attack_stats")
    attacks = cur.fetchall()

    conn.close()

    return {
        "total_requests": total,
        "blacklisted_ips": blocked,
        "attack_distribution": attacks
    }
