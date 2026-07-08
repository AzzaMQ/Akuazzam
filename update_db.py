import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
ALTER TABLE links
ADD COLUMN clicks INTEGER DEFAULT 0
""")

conn.commit()
conn.close()

print("Kolom clicks berhasil ditambahkan")