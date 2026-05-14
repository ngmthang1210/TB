import sqlite3

DB_PATH = "/home/TB/mysite/inventory.db"

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("DROP VIEW IF EXISTS v_device_latest_event")

cur.execute("""
CREATE VIEW v_device_latest_event AS
SELECT
    d.id AS device_id,
    d.code,
    d.name,
    d.category,
    d.model,
    d.serial_number,
    d.location,
    d.status,
    e.id AS event_id,
    e.event_type,
    e.event_date,
    e.serial_kd,
    e.valid_until,
    e.certificate_no,
    e.provider_name,
    e.result,
    e.note
FROM device d
LEFT JOIN device_event e
    ON e.id = (
        SELECT de.id
        FROM device_event de
        WHERE de.device_id = d.id
        ORDER BY de.event_date DESC, de.id DESC
        LIMIT 1
    )
""")

conn.commit()
conn.close()

print("Da tao view v_device_latest_event")