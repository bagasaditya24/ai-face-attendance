import sqlite3

conn = sqlite3.connect("database.db")

cursor = conn.cursor()

# Table users
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    image TEXT
)
""")

# Table attendance
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    check_in TEXT,
    check_out TEXT
)
""")

conn.commit()
conn.close()

print("Database berhasil dibuat!")