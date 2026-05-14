from flask import Flask, request, redirect, render_template
import sqlite3

app = Flask(__name__)
DB_PATH = "/home/TB/mysite/inventory.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/", methods=["GET"])
def index():
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()
    keyword = request.args.get("keyword", "").strip()

    query = "SELECT * FROM device WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)

    if status:
        query += " AND status = ?"
        params.append(status)

    if keyword:
        query += " AND (code LIKE ? OR name LIKE ? OR model LIKE ? OR serial_number LIKE ? OR location LIKE ?)"
        kw = f"%{keyword}%"
        params.extend([kw, kw, kw, kw, kw])

    query += " ORDER BY id DESC"

    conn = get_conn()
    devices = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        "index.html",
        devices=devices,
        category=category,
        status=status,
        keyword=keyword
    )

@app.route("/add", methods=["GET", "POST"])
def add_device():
    message = ""

    if request.method == "POST":
        code = request.form.get("code", "").strip()
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        model = request.form.get("model", "").strip()
        serial_number = request.form.get("serial_number", "").strip()
        location = request.form.get("location", "").strip()
        status = request.form.get("status", "ACTIVE").strip()

        try:
            conn = get_conn()
            conn.execute(
                """
                INSERT INTO device (code, name, category, model, serial_number, location, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (code, name, category, model, serial_number, location, status)
            )
            conn.commit()
            conn.close()
            return redirect("/")
        except sqlite3.IntegrityError:
            message = "Ma thiet bi da ton tai, vui long nhap ma khac."
        except Exception as e:
            message = f"Loi khi luu du lieu: {e}"

    return render_template("add_device.html", message=message)

@app.route("/edit/<int:device_id>", methods=["GET", "POST"])
def edit_device(device_id):
    conn = get_conn()

    if request.method == "POST":
        code = request.form.get("code", "").strip()
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        model = request.form.get("model", "").strip()
        serial_number = request.form.get("serial_number", "").strip()
        location = request.form.get("location", "").strip()
        status = request.form.get("status", "ACTIVE").strip()

        try:
            conn.execute(
                """
                UPDATE device
                SET code = ?, name = ?, category = ?, model = ?, serial_number = ?, location = ?, status = ?
                WHERE id = ?
                """,
                (code, name, category, model, serial_number, location, status, device_id)
            )
            conn.commit()
            conn.close()
            return redirect("/")
        except sqlite3.IntegrityError:
            device = conn.execute("SELECT * FROM device WHERE id = ?", (device_id,)).fetchone()
            conn.close()
            return render_template(
                "edit_device.html",
                device=device,
                message="Ma thiet bi da ton tai, vui long nhap ma khac."
            )
        except Exception as e:
            conn.close()
            return f"Loi khi cap nhat du lieu: {e}"

    device = conn.execute("SELECT * FROM device WHERE id = ?", (device_id,)).fetchone()
    conn.close()

    if device is None:
        return "Khong tim thay thiet bi"

    return render_template("edit_device.html", device=device, message="")
@app.route("/delete/<int:device_id>")
def delete_device(device_id):
    conn = get_conn()
    device = conn.execute("SELECT * FROM device WHERE id = ?", (device_id,)).fetchone()

    if device is None:
        conn.close()
        return "Khong tim thay thiet bi"

    conn.execute("UPDATE device SET status = 'INACTIVE' WHERE id = ?", (device_id,))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/add_event/<int:device_id>", methods=["GET", "POST"])
def add_event(device_id):
    conn = get_conn()
    device = conn.execute("SELECT * FROM device WHERE id = ?", (device_id,)).fetchone()

    if device is None:
        conn.close()
        return "Không tìm thấy thiết bị"

    message = ""

    if request.method == "POST":
        event_type = request.form.get("event_type", "").strip()
        event_date = request.form.get("event_date", "").strip()
        serial_kd = request.form.get("serial_kd", "").strip()  # Serial kiểm định
        valid_until = request.form.get("valid_until", "").strip()
        certificate_no = request.form.get("certificate_no", "").strip()
        provider_name = request.form.get("provider_name", "").strip()
        result = request.form.get("result", "").strip()
        note = request.form.get("note", "").strip()

        try:
            conn.execute(
                """
                INSERT INTO device_event (device_id, event_type, event_date, serial_kd, valid_until, certificate_no, provider_name, result, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (device_id, event_type, event_date, serial_kd, valid_until, certificate_no, provider_name, result, note)
            )
            conn.commit()
            conn.close()
            return redirect(f"/device/{device_id}")
        except Exception as e:
            message = f"Lỗi khi lưu thông tin kiểm định/hiệu chuẩn: {e}"

    conn.close()

    return render_template("add_event.html", device=device, message=message)

@app.route("/device/<int:device_id>")
def device_detail(device_id):
    conn = get_conn()
    device = conn.execute("SELECT * FROM device WHERE id = ?", (device_id,)).fetchone()
    if device is None:
        conn.close()
        return "Không tìm thấy thiết bị"

    events = conn.execute("SELECT * FROM device_event WHERE device_id = ?", (device_id,)).fetchall()
    conn.close()

    return render_template("device_detail.html", device=device, events=events)

@app.route("/edit_event/<int:event_id>", methods=["GET", "POST"])
def edit_event(event_id):
    conn = get_conn()
    event = conn.execute("SELECT * FROM device_event WHERE id = ?", (event_id,)).fetchone()

    if event is None:
        conn.close()
        return "Không tìm thấy sự kiện kiểm định/hiệu chuẩn"

    message = ""

    if request.method == "POST":
        event_type = request.form.get("event_type", "").strip()
        event_date = request.form.get("event_date", "").strip()
        serial_kd = request.form.get("serial_kd", "").strip()
        valid_until = request.form.get("valid_until", "").strip()
        certificate_no = request.form.get("certificate_no", "").strip()
        provider_name = request.form.get("provider_name", "").strip()
        result = request.form.get("result", "").strip()
        note = request.form.get("note", "").strip()

        try:
            conn.execute(
                """
                UPDATE device_event
                SET event_type = ?, event_date = ?, serial_kd = ?, valid_until = ?, certificate_no = ?, provider_name = ?, result = ?, note = ?
                WHERE id = ?
                """,
                (event_type, event_date, serial_kd, valid_until, certificate_no, provider_name, result, note, event_id)
            )
            conn.commit()
            conn.close()
            return redirect(f"/device/{event['device_id']}")
        except Exception as e:
            message = f"Lỗi khi cập nhật sự kiện: {e}"

    conn.close()

    return render_template("edit_event.html", event=event, message=message)

@app.route("/delete_event/<int:event_id>")
def delete_event(event_id):
    conn = get_conn()
    event = conn.execute("SELECT * FROM device_event WHERE id = ?", (event_id,)).fetchone()

    if event is None:
        conn.close()
        return "Không tìm thấy sự kiện kiểm định/hiệu chuẩn"

    conn.execute("DELETE FROM device_event WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()

    return redirect(f"/device/{event['device_id']}")
import pandas as pd

import os

@app.route("/download_report")
def download_report():
    conn = get_conn()

    query = "SELECT * FROM device"
    devices = pd.read_sql_query(query, conn)
    conn.close()

    # Tạo thư mục static nếu chưa có
    output_dir = '/home/TB/mysite/static/reports'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Lưu báo cáo vào thư mục static
    output_file = os.path.join(output_dir, 'device_report.xlsx')
    devices.to_excel(output_file, index=False, engine='openpyxl')

    # Trả về link tải báo cáo
    return redirect(f'/static/reports/device_report.xlsx')

@app.route("/report_due")
def report_due():
    due_type = request.args.get("due_type", "").strip()

    base_query = """
        SELECT *
        FROM v_device_latest_event
        WHERE status = 'ACTIVE'
    """

    params = []

    if due_type == "due_30":
        base_query += """
            AND valid_until IS NOT NULL
            AND date(valid_until) >= date('now')
            AND date(valid_until) <= date('now', '+30 day')
        """
    elif due_type == "expired":
        base_query += """
            AND valid_until IS NOT NULL
            AND date(valid_until) < date('now')
        """
    elif due_type == "no_event":
        base_query += """
            AND event_id IS NULL
        """

    base_query += " ORDER BY valid_until ASC, code ASC"

    conn = get_conn()
    rows = conn.execute(base_query, params).fetchall()
    conn.close()

    return render_template("report_due.html", rows=rows, due_type=due_type)