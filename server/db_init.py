import sqlite3

conn = sqlite3.connect("ai_waf.db")
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS request_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT,
    action TEXT,
    confidence REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP    
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS ip_reputation(
    ip TEXT PRIMARY KEY,
    strikes INTEGER DEFAULT 0,
    is_blacklisted INTEGER DEFAULT 0
    )
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS attack_stats (
    attack_type TEXT PRIMARY KEY,
    count INTEGER DEFAULT 1
)
""")

conn.commit()
conn.close()

print("✅ Database initialized successfully.")