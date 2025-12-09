import os
import sqlite3
from werkzeug.security import generate_password_hash

import datetime



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "member.db")
DB_NAME = "users.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

# ✅ register_user 改成四個參數
def register_user(username, email, phone, password):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        password_hash = generate_password_hash(password)
        now = datetime.datetime.now()  # 本機時間
        cursor.execute("""
            INSERT INTO members (username, email, phone, password_hash, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (username, email, phone, password_hash, now))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def check_user_exists(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    conn.close()
    return user

# 🔥 你缺少的就是這段：取得所有會員資料
def get_all_members():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("  SELECT id  ,   username  ,   email  , phone  , created_at FROM members")
    members = cursor.fetchall()
    conn.close()
    return members


# 刪除會員
def delete_member(member_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM members WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()


# 編輯會員
def update_member(member_id, username, email, phone):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE members SET username = ?, email = ?, phone = ?
            WHERE id = ?
        """, (username, email, phone, member_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()