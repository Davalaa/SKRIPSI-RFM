import sqlite3
import bcrypt
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    if count == 0:
        password_hash = bcrypt.hashpw(b"admin123", bcrypt.gensalt()).decode()
        cursor.execute(
            "INSERT INTO users (username, password_hash, full_name) VALUES (?, ?, ?)",
            ("admin", password_hash, "Administrator")
        )
        conn.commit()

    cursor.close()
    conn.close()


def verify_login(username: str, password: str):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT password_hash, full_name FROM users WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if row is None:
            return False, None

        password_hash, full_name = row
        if bcrypt.checkpw(password.encode(), password_hash.encode()):
            return True, full_name
        return False, None

    except Exception as e:
        raise RuntimeError(f"Koneksi database gagal: {e}")