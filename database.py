import os
import sqlite3
from werkzeug.security import generate_password_hash
from datetime import datetime

# 統一資料庫名稱
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "users.db")

# 建立連線（Row 格式可用 m['username'] 或 m.username）
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# 建立資料表
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            id_number TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            birthday TEXT NOT NULL,
            bank_account TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# 註冊會員
def register_user(username, id_number, email, phone, birthday, bank_account, password):
    conn = get_db_connection()
    cursor = conn.cursor()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO users (username, id_number, email, phone, birthday, bank_account, password, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (username, id_number, email, phone, birthday, bank_account, password, now))

    conn.commit()
    conn.close()


# 查 email 是否存在
def email_exists(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    conn.close()
    return user is not None


# 查身分證是否存在
def id_exists(id_number):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE id_number=?", (id_number,))
    user = cursor.fetchone()
    conn.close()
    return user is not None


# 登入
def get_user_by_email_password(email, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM users
        WHERE email = ? AND password = ?
    """, (email, password))
    user = cursor.fetchone()
    conn.close()
    return user


# 後台：取得所有會員
def get_all_members():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, username, id_number, email, phone, birthday, bank_account, created_at
        FROM users
        ORDER BY id DESC
    """)
    members = cursor.fetchall()
    conn.close()
    return members


def update_member_all(member_id, username, id_number, email, phone, birthday, bank_account, password=None):
    conn = get_db_connection()
    cursor = conn.cursor()

    if password:  # 有填新密碼
        cursor.execute("""
            UPDATE users 
            SET username=?, id_number=?, email=?, phone=?, birthday=?, bank_account=?, password=?
            WHERE id=?
        """, (username, id_number, email, phone, birthday, bank_account, password, member_id))
    else:  # 未改密碼
        cursor.execute("""
            UPDATE users 
            SET username=?, id_number=?, email=?, phone=?, birthday=?, bank_account=?
            WHERE id=?
        """, (username, id_number, email, phone, birthday, bank_account, member_id))

    conn.commit()
    conn.close()


# 刪除會員（修正：指向 users 表）
def delete_member(member_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (member_id,))
    conn.commit()
    conn.close()

# 取得單一會員
def get_member_by_id(member_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (member_id,))
    member = cursor.fetchone()
    conn.close()
    return member

# 更新會員資料（全部欄位）
def update_member(member_id, username, id_number, email, phone, birthday, bank_account, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE users
            SET username=?, id_number=?, email=?, phone=?, birthday=?, bank_account=?, password=?
            WHERE id=?
        """, (username, id_number, email, phone, birthday, bank_account, password, member_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
