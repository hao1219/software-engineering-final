import sqlite3
import hashlib
from datetime import datetime

class CinemaMemberDB:
    def __init__(self, db_name='cinema_members.db'):
        self.db_name = db_name
        self.create_tables()
    
    def get_connection(self):
        """建立資料庫連接"""
        return sqlite3.connect(self.db_name)
    
    def create_tables(self):
        """建立會員資料表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 會員資料表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS members (
                member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT NOT NULL,
                phone TEXT,
                birthday DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """密碼加密"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_member(self, email, password, name, phone=None, birthday=None):
        """會員註冊"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            password_hash = self.hash_password(password)
            cursor.execute('''
                INSERT INTO members (email, password_hash, name, phone, birthday)
                VALUES (?, ?, ?, ?, ?)
            ''', (email, password_hash, name, phone, birthday))
            
            member_id = cursor.lastrowid
            
            conn.commit()
            return {'success': True, 'member_id': member_id, 'message': '註冊成功！'}
        
        except sqlite3.IntegrityError:
            return {'success': False, 'message': '此信箱已被註冊'}
        finally:
            conn.close()
    
    def login(self, email, password):
        """會員登入"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT member_id, name, email
            FROM members
            WHERE email = ? AND password_hash = ?
        ''', (email, password_hash))
        
        member = cursor.fetchone()
        
        if member:
            result = {
                'success': True,
                'member_id': member[0],
                'name': member[1],
                'email': member[2]
            }
        else:
            result = {'success': False, 'message': '帳號或密碼錯誤'}
        
        conn.close()
        return result
    
    def get_member_info(self, member_id):
        """取得會員資訊"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT member_id, name, email, phone, birthday, created_at
            FROM members
            WHERE member_id = ?
        ''', (member_id,))
        
        member = cursor.fetchone()
        conn.close()
        
        if member:
            return {
                'member_id': member[0],
                'name': member[1],
                'email': member[2],
                'phone': member[3],
                'birthday': member[4],
                'created_at': member[5]
            }
        return None
    
    def get_all_members(self):
        """取得所有會員列表"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT member_id, name, email, phone, birthday, created_at
            FROM members
            ORDER BY created_at DESC
        ''')
        
        members = cursor.fetchall()
        conn.close()
        
        return members
    
    def update_member_info(self, member_id, name=None, phone=None, birthday=None):
        """更新會員資料"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if name:
            updates.append("name = ?")
            params.append(name)
        if phone:
            updates.append("phone = ?")
            params.append(phone)
        if birthday:
            updates.append("birthday = ?")
            params.append(birthday)
        
        if updates:
            params.append(member_id)
            query = f"UPDATE members SET {', '.join(updates)} WHERE member_id = ?"
            cursor.execute(query, params)
            conn.commit()
        
        conn.close()
        return {'success': True, 'message': '資料更新成功'}
    
    def delete_member(self, member_id):
        """刪除會員"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM members WHERE member_id = ?', (member_id,))
        
        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            return {'success': True, 'message': '會員已刪除'}
        else:
            conn.close()
            return {'success': False, 'message': '找不到該會員'}


# 單獨測試用
if __name__ == '__main__':
    db = CinemaMemberDB()
    print("資料庫初始化成功！")
    
    # 測試註冊
    result = db.register_member(
        email='test@example.com',
        password='password123',
        name='測試用戶',
        phone='0912345678'
    )
    print('註冊結果:', result)
    
    # 測試登入
    login_result = db.login('test@example.com', 'password123')
    print('登入結果:', login_result)
    
    # 測試查詢所有會員
    members = db.get_all_members()
    print('會員總數:', len(members))