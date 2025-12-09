from flask import Blueprint, request, jsonify, session
import sqlite3
import os

# 建立 Blueprint
db_api = Blueprint('db_api', __name__)

DB_NAME = "member.db"

# ✅ 取得資料庫連線
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ✅ 建立會員資料表
def init_db():
    if not os.path.exists(DB_NAME):
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT
            )
        """)
        conn.commit()
        conn.close()
        print("✅ 會員資料表建立完成")

# ✅ 會員註冊 API
@db_api.route("/api/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if not username or not password:
        return jsonify({"success": False, "message": "帳號密碼不能為空"}), 400

    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO members (username, password, email) VALUES (?, ?, ?)",
            (username, password, email)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "註冊成功"})
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "帳號已存在"}), 409


# ✅ 會員登入 API
@db_api.route("/api/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM members WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()
    conn.close()

    if user:
        session["user"] = username
        return jsonify({"success": True, "message": "登入成功"})
    else:
        return jsonify({"success": False, "message": "帳號或密碼錯誤"}), 401
