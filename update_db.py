import sqlite3

DB_PATH = "/home/TB/mysite/inventory.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Tạo view cho thiết bị
cur.execute("""
CREATE VIEW IF NOT EXISTS device_view AS
SELECT * FROM device
""")

conn.commit()
conn.close()

print("Đã tạo view device_view")