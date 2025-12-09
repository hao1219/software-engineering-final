import sqlite3

conn = sqlite3.connect("member.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM members")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()
