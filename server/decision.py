import sqlite3

BLOCK_THRESHOLD = 0.80
MONITOR_THRESHOLD = 0.60

def decide(ip, confidence):
    conn = sqlite3.connect("ai_waf.db")
    cur = conn.cursor()

    cur.execute("INSERT OR IGNORE INTO ip_reputation(ip) VALUES(?)", (ip,))

    if confidence > BLOCK_THRESHOLD:
        cur.execute("UPDATE ip_reputation SET strikes = strikes + 1 WHERE ip=?", (ip,))
        cur.execute("SELECT strikes FROM ip_reputation WHERE ip=?", (ip,))
        strikes = cur.fetchone()[0]

        if strikes >= 5:
            cur.execute("UPDATE ip_reputation SET is_blacklisted=1 WHERE ip=?", (ip,))
            conn.commit()
            conn.close()
            return "BLOCK"

        conn.commit()
        conn.close()
        return "MONITOR"

    conn.commit()
    conn.close()
    return "ALLOW"