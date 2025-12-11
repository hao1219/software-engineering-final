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

def init_order_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 建立電影表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        poster_url TEXT,
        description TEXT
    )
    """)

    # 建立場次表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS showtimes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        movie_id INTEGER NOT NULL,
        theater_name TEXT NOT NULL,
        show_date TEXT NOT NULL,
        show_time TEXT NOT NULL
    )
    """)

    # 建立訂單主表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        showtime_id INTEGER NOT NULL,
        total_price INTEGER,
        order_status TEXT,
        created_at TEXT
    )
    """)

    # 建立訂單票種表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_tickets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        ticket_type TEXT,
        qty INTEGER
    )
    """)

    # 建立訂單座位表
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS order_seats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        seat_code TEXT
    )
    """)

    conn.commit()
    conn.close()


def get_orders_by_user(user_id):
    """
    回傳 list of dict，每筆訂單包含：
    id, movie_title, theater_name, datetime, ticket_count, status
    """
    conn = get_db_connection()
    cur = conn.cursor()
    
    orders = cur.execute("""
        SELECT o.id, m.title AS movie_title,
               s.theater_name,
               s.show_date || ' ' || s.show_time AS datetime,
               o.total_price, o.order_status
        FROM orders o
        JOIN showtimes s ON o.showtime_id = s.id
        JOIN movies m ON s.movie_id = m.id
        WHERE o.user_id = ?
        ORDER BY o.created_at DESC
    """, (user_id,)).fetchall()
    
    result = []
    for o in orders:
        tickets = cur.execute(
            "SELECT SUM(qty) AS ticket_count FROM order_tickets WHERE order_id=?",
            (o["id"],)
        ).fetchone()
        result.append({
            "id": o["id"],
            "movie_title": o["movie_title"],
            "theater_name": o["theater_name"],
            "datetime": o["datetime"],
            "ticket_count": tickets["ticket_count"] if tickets["ticket_count"] else 0,
            "status": o["order_status"]
        })
    return result
def insert_test_orders():
    """
    插入測試資料：movies / showtimes / orders / order_tickets / order_seats
    """
    conn = get_db_connection()
    cur = conn.cursor()

    # --- 1. 測試電影 ---
    cur.execute("INSERT INTO movies (title, poster_url, description) VALUES (?, ?, ?)",
                ("電影名稱A", "/static/img/movie_f1.jpg", "測試電影描述"))
    movie_id = cur.lastrowid

    # --- 2. 測試場次 ---
    cur.execute("""
        INSERT INTO showtimes (movie_id, theater_name, show_date, show_time)
        VALUES (?, ?, ?, ?)
    """, (movie_id, "台北信義威力影城", "2025-12-25", "19:30"))
    showtime_id = cur.lastrowid

    # --- 3. 測試訂單 ---
    cur.execute("""
        INSERT INTO orders (user_id, showtime_id, total_price, order_status, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (1, showtime_id, 500, "已完成", "2025-12-06 10:00:00"))
    order_id = cur.lastrowid

    # --- 4. 測試票種 ---
    cur.execute("""
        INSERT INTO order_tickets (order_id, ticket_type, qty)
        VALUES (?, ?, ?)
    """, (order_id, "全票", 2))

    # --- 5. 測試座位 ---
    cur.execute("""
        INSERT INTO order_seats (order_id, seat_code)
        VALUES (?, ?), (?, ?)
    """, (order_id, "G10", order_id, "G11"))

    conn.commit()
    conn.close()
    print("測試訂單資料已建立！")

