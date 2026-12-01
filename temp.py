import sqlite3

conn = sqlite3.connect(r"C:\Users\izzyk\Downloads\Isaac Kriegsman Internship\IRK16_Photos.db")
c = conn.cursor()

c.execute("PRAGMA table_info(photos)")
for row in c.fetchall():
    print(row)

conn.close()