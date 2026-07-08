import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Profile
cursor.execute("""
INSERT INTO profile (name,bio,photo)
VALUES (?,?,?)
""",(
    "Azzam Al Qassam",
    "Content Creator • Crypto • Finance",
    ""
))

# Links
links = [
    ("Instagram","https://instagram.com",""),
    ("TikTok","https://tiktok.com",""),
    ("YouTube","https://youtube.com",""),
    ("Facebook","https://facebook.com","")
]

cursor.executemany("""
INSERT INTO links (title,url,image)
VALUES (?,?,?)
""", links)

conn.commit()
conn.close()

print("Data awal berhasil ditambahkan!")