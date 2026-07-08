import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Profile
cursor.execute("""
CREATE TABLE IF NOT EXISTS profile (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    bio TEXT,
    photo TEXT
)
""")

# Social Links
cursor.execute("""
CREATE TABLE IF NOT EXISTS links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    image TEXT
)
""")

conn.commit()
conn.close()

print("Database berhasil dibuat!")