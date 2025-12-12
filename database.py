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
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            birthday TEXT NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    # 創建訂單資料表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            movie_title TEXT NOT NULL,
            theater_name TEXT NOT NULL,
            show_date TEXT NOT NULL,
            show_time TEXT NOT NULL,
            seats TEXT NOT NULL,
            ticket_count INTEGER NOT NULL,
            total_price INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            payment_method TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    conn.commit()
    conn.close()


# 註冊會員
def register_user(username, email, phone, birthday, password):
    conn = get_db_connection()
    cursor = conn.cursor()

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO users (username, email, phone, birthday, password, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, email, phone, birthday, password, now))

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
        SELECT id, username, email, phone, birthday, created_at
        FROM users
        ORDER BY id DESC
    """)
    members = cursor.fetchall()
    conn.close()
    return members


def update_member_all(member_id, username, email, phone, birthday, password=None):
    conn = get_db_connection()
    cursor = conn.cursor()

    if password:  # 有填新密碼
        cursor.execute("""
            UPDATE users 
            SET username=?, email=?, phone=?, birthday=?, password=?
            WHERE id=?
        """, (username, email, phone, birthday, password, member_id))
    else:  # 未改密碼
        cursor.execute("""
            UPDATE users 
            SET username=?, email=?, phone=?, birthday=?
            WHERE id=?
        """, (username, email, phone, birthday, member_id))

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
def update_member(member_id, username, email, phone, birthday, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE users
            SET username=?, email=?, phone=?, birthday=?, password=?
            WHERE id=?
        """, (username, email, phone, birthday, password, member_id))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# 訂單相關函數
def get_user_orders(user_id):
    """取得使用者的所有訂單"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, movie_title, theater_name, show_date, show_time, 
               seats, ticket_count, total_price, status, payment_method, created_at
        FROM orders 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (user_id,))
    orders = cursor.fetchall()
    conn.close()
    return orders


def get_order_by_id(order_id, user_id=None):
    """取得特定訂單詳情"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if user_id:
        # 只能查看自己的訂單
        cursor.execute("""
            SELECT * FROM orders 
            WHERE id = ? AND user_id = ?
        """, (order_id, user_id))
    else:
        # 管理員可查看所有訂單
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
    
    order = cursor.fetchone()
    conn.close()
    return order


def create_order(user_id, movie_title, theater_name, show_date, show_time, 
                seats, ticket_count, total_price, payment_method="credit_card"):
    """創建新訂單"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute("""
        INSERT INTO orders (user_id, movie_title, theater_name, show_date, 
                          show_time, seats, ticket_count, total_price, 
                          status, payment_method, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'confirmed', ?, ?)
    """, (user_id, movie_title, theater_name, show_date, show_time, 
          seats, ticket_count, total_price, payment_method, now))
    
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return order_id


def create_sample_orders():
    """創建一些示例訂單用於測試"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 檢查是否已有訂單，避免重複創建
    cursor.execute("SELECT COUNT(*) FROM orders")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # 創建一些示例訂單
        sample_orders = [
            (1, "阿凡達：火與燼", "台北信義威力影城", "2025-12-20", "19:30", "G10,G11", 2, 560, "confirmed", "credit_card", "2025-12-10 14:30:00"),
            (1, "動物方城市 2", "台北西門威力影城", "2025-12-15", "15:00", "F5,F6,F7", 3, 840, "confirmed", "credit_card", "2025-12-08 10:15:00"),
            (1, "魔法壞女巫：第二部", "新竹大遠百威力影城", "2025-12-25", "21:00", "H12,H13", 2, 600, "pending", "bank_transfer", "2025-12-12 16:45:00"),
        ]
        
        cursor.executemany("""
            INSERT INTO orders (user_id, movie_title, theater_name, show_date, 
                              show_time, seats, ticket_count, total_price, 
                              status, payment_method, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_orders)
        
        conn.commit()
    
    conn.close()