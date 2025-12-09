from flask import Blueprint, request, jsonify, session
import sqlite3
import os

db_api = Blueprint('db_api', __name__)
DB_NAME = "member.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ✅ 建立/升級會員資料表
def init_db():
    if not os.path.exists(DB_NAME):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                password TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()
        print("✅ 會員資料表建立完成")

# 註冊 API
@db_api.route("/api/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")
    password = data.get("password")

    if not name or not email or not password:
        return jsonify({"success": False, "message": "姓名、Email、密碼不能為空"}), 400

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO members (name, email, phone, password) VALUES (?, ?, ?, ?)",
            (name, email, phone, password)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "註冊成功"})
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "Email 已存在"}), 409

# 登入 API
@db_api.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM members WHERE email=? AND password=?",
        (email, password)
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        session["user"] = email
        return jsonify({"success": True, "message": "登入成功"})
    else:
        return jsonify({"success": False, "message": "帳號或密碼錯誤"}), 401
