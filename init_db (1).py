import sqlite3

DB_PATH = "/home/TB/mysite/inventory.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS device (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    model TEXT,
    serial_number TEXT,
    location TEXT,
    status TEXT DEFAULT 'ACTIVE'
)
""")

conn.commit()
conn.close()

print("Da tao xong database:", DB_PATH)