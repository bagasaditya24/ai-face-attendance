import cv2
import sqlite3
import time
from datetime import datetime
from deepface import DeepFace

cam = cv2.VideoCapture(0)

# Waktu scan terakhir
last_scan_time = 0

while True:

    ret, frame = cam.read()

    cv2.imshow("Face Attendance", frame)

    # Tombol ESC
    if cv2.waitKey(1) == 27:
        break

    current_time = time.time()

    # Scan tiap 3 detik
    if current_time - last_scan_time < 3:
        continue

    last_scan_time = current_time

    try:

        print("Scanning face...")

        result = DeepFace.find(
            img_path=frame,
            db_path="faces",
            enforce_detection=False,
            silent=True
        )

        # Kalau wajah ketemu
        if len(result[0]) > 0:

            identity = result[0]['identity'][0]

            # Ambil nama file
            name = identity.split("\\")[-1].split(".")[0]

            print(f"Welcome {name}")

            now = datetime.now()

            date = now.strftime("%Y-%m-%d")
            time_now = now.strftime("%H:%M:%S")

            # CONNECT DATABASE
            conn = sqlite3.connect("./database.db")

            cursor = conn.cursor()

            # Cek attendance hari ini
            cursor.execute("""
            SELECT * FROM attendance
            WHERE name = ? AND date = ?
            """, (name, date))

            existing = cursor.fetchone()

            # Kalau belum ada check in
            if not existing:

                cursor.execute("""
                INSERT INTO attendance
                (name, date, check_in, check_out)
                VALUES (?, ?, ?, ?)
                """, (name, date, time_now, ""))

                print("Check In berhasil!")

            # Kalau sudah ada tapi belum checkout
            else:

                if existing[4] == "":

                    cursor.execute("""
                    UPDATE attendance
                    SET check_out = ?
                    WHERE id = ?
                    """, (time_now, existing[0]))

                    print("Check Out berhasil!")

            conn.commit()
            print("Data berhasil masuk database!")
            conn.close()

            # Tutup kamera otomatis
            break

    except Exception as e:

        print("Error:", e)

cam.release()

cv2.destroyAllWindows()