from flask import Flask, render_template, redirect, request, send_file
import sqlite3
import subprocess
import os
from openpyxl import Workbook
from datetime import datetime

app = Flask(__name__)


@app.route("/")
def index():

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    # Ambil bulan dari URL
    selected_month = request.args.get("month")

    # Kalau belum pilih bulan
    if not selected_month:

        selected_month = datetime.now().strftime("%Y-%m")

    # Attendance data berdasarkan bulan
    cursor.execute("""
    SELECT * FROM attendance
    WHERE strftime('%Y-%m', date) = ?
    ORDER BY id DESC
    """, (selected_month,))

    attendance_data = cursor.fetchall()

    # Total attendance bulan dipilih
    cursor.execute("""
    SELECT COUNT(DISTINCT date)
    FROM attendance
    WHERE strftime('%Y-%m', date) = ?
    """, (selected_month,))

    monthly_total = cursor.fetchone()[0]

    conn.close()

    # Format title bulan
    current_month = datetime.strptime(
        selected_month,
        "%Y-%m"
    ).strftime("%B %Y")

    return render_template(
        "index.html",
        attendance=attendance_data,
        monthly_total=monthly_total,
        current_month=current_month,
        selected_month=selected_month
    )


# Route untuk start attendance
@app.route("/start")
def start():

    subprocess.run([
        "py",
        "-3.11",
        "recognize.py"
    ])

    return redirect("/")


# Add User Page
@app.route("/add-user")
def add_user_page():

    return render_template("add_user.html")


# Save User
@app.route("/save-user", methods=["POST"])
def save_user():

    name = request.form["name"]

    image = request.files["image"]

    filename = f"{name}.jpg"

    filepath = os.path.join("faces", filename)

    image.save(filepath)

    # Save user ke database
    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO users (name, image)
    VALUES (?, ?)
    """, (name, filename))

    conn.commit()

    conn.close()

    return redirect("/")


# Export Excel
@app.route("/export-excel")
def export_excel():

    report_type = request.args.get("type")

    month = request.args.get("month")

    year = request.args.get("year")

    conn = sqlite3.connect("database.db")

    cursor = conn.cursor()

    # MONTHLY REPORT
    if report_type == "monthly":

        selected_date = f"{year}-{month}"

        cursor.execute("""
        SELECT name, date, check_in, check_out
        FROM attendance
        WHERE strftime('%Y-%m', date) = ?
        ORDER BY id DESC
        """, (selected_date,))

        filename = f"attendance_{selected_date}.xlsx"

    # YEARLY REPORT
    else:

        cursor.execute("""
        SELECT name, date, check_in, check_out
        FROM attendance
        WHERE strftime('%Y', date) = ?
        ORDER BY id DESC
        """, (year,))

        filename = f"attendance_{year}.xlsx"

    data = cursor.fetchall()

    conn.close()

    # Create Excel
    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Attendance Report"

    # Header
    headers = [
        "Name",
        "Date",
        "Check In",
        "Check Out"
    ]

    sheet.append(headers)

    # Attendance data
    for row in data:

        sheet.append(row)

    workbook.save(filename)

    return send_file(
        filename,
        as_attachment=True
    )


# Export Page
@app.route("/export-page")
def export_page():

    return render_template("export.html")


if __name__ == "__main__":
    app.run(debug=True)
