# database.py
# -----------------------------------------
# 負責所有 SQLite 資料庫操作
# -----------------------------------------

import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

DB_NAME = "member.db"


# =========================================
# 建立資料表（若不存在）
# =========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    conn.commit()
    conn.close()


# =========================================
# 新增會員（註冊）
# =========================================
def register_user(username, email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    hashed_pw = generate_password_hash(password)

    try:
        cursor.execute(
            "INSERT INTO members (username, email, password) VALUES (?, ?, ?)",
            (username, email, hashed_pw)
        )
        conn.commit()
        conn.close()
        return True

    except sqlite3.IntegrityError:
        # username 或 email 重複
        conn.close()
        return False


# =========================================
# 查詢會員（登入用）
# =========================================
def login_user(email, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT id, username, password FROM members WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and check_password_hash(user[2], password):
        return {"id": user[0], "username": user[1]}
    return None
