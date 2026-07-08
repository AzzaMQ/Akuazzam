import os
import sqlite3
import smtplib

from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session
)
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 1. Pastikan load_dotenv membaca file .env secara absolut di server
basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# 2. Buat folder upload menggunakan path absolut agar tidak error saat upload gambar
UPLOAD_FOLDER = os.path.join(basedir, "static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
GMAIL_EMAIL = os.getenv("GMAIL_EMAIL")

# 3. Perbaiki fungsi koneksi database agar selalu mengarah ke folder project kamu
def get_db():
    db_path = os.path.join(basedir, "database.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():

    conn = get_db()

    profile = conn.execute(
        "SELECT * FROM profile LIMIT 1"
    ).fetchone()

    links = conn.execute(
        "SELECT * FROM links"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        profile=profile,
        links=links
    )

@app.route("/admin")
def admin():

    if not session.get("admin"):
        return redirect("/admin/login")

    conn = get_db()

    links = conn.execute(
        "SELECT * FROM links"
    ).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        links=links
    )

@app.route("/admin/add-link", methods=["GET", "POST"])
def add_link():

    if not session.get("admin"):
        return redirect("/admin/login")

    if request.method == "POST":

        title = request.form["title"]
        url = request.form["url"]
        glow_color = request.form["glow_color"]

        image = None

        if "image" in request.files:

            file = request.files["image"]

            if file.filename != "":

                filename = file.filename

                file.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        filename
                    )
                )

                image = filename

        conn = get_db()
        conn.execute(
            """
        INSERT INTO links
       (title, url, image, glow_color)
       VALUES (?, ?, ?, ?)
        """,
    (
        title,
        url,
        image,
        glow_color
    )
)

        conn.commit()
        conn.close()

        return redirect("/admin")

    return render_template("add_link.html")

@app.route("/admin/edit/<int:id>", methods=["GET", "POST"])
def edit_link(id):

    if not session.get("admin"):
     return redirect("/admin/login")

    conn = get_db()

    if request.method == "POST":

        title = request.form["title"]
        url = request.form["url"]
        glow_color = request.form["glow_color"]

        conn.execute(
    """
    UPDATE links
    SET
        title = ?,
        url = ?,
        glow_color = ?
    WHERE id = ?
    """,
    (
        title,
        url,
        glow_color,
        id
    )
)

        conn.commit()
        conn.close()

        return redirect("/admin")

    link = conn.execute(
        "SELECT * FROM links WHERE id = ?",
        (id,)
    ).fetchone()

    conn.close()

    return render_template(
        "edit_link.html",
        link=link
    )

@app.route("/admin/delete/<int:id>")
def delete_link(id):

    if not session.get("admin"):
     return redirect("/admin/login")

    conn = get_db()

    conn.execute(
        "DELETE FROM links WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/admin/profile", methods=["GET", "POST"])
def profile():

    if not session.get("admin"):
     return redirect("/admin/login")

    conn = get_db()

    if request.method == "POST":

        name = request.form["name"]
        bio = request.form["bio"]

        photo = None

        if "photo" in request.files:

            file = request.files["photo"]

            if file.filename != "":

                filename = file.filename

                file.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        filename
                    )
                )

                photo = filename

        if photo:

            conn.execute(
                """
                UPDATE profile
                SET name=?, bio=?, photo=?
                WHERE id=1
                """,
                (name, bio, photo)
            )

        else:

            conn.execute(
                """
                UPDATE profile
                SET name=?, bio=?
                WHERE id=1
                """,
                (name, bio)
            )

        conn.commit()

        conn.close()

        return redirect("/")

    profile = conn.execute(
        "SELECT * FROM profile LIMIT 1"
    ).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile
    )

@app.route("/admin/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if (
    username == ADMIN_USERNAME
    and
    password == ADMIN_PASSWORD
):

            session["admin"] = True

            return redirect("/admin")

    return render_template("login.html")

@app.route("/admin/logout")
def logout():

    session.clear()

    return redirect("/admin/login")

@app.route("/go/<int:id>")
def go(id):

    conn = get_db()

    link = conn.execute(
        "SELECT * FROM links WHERE id=?",
        (id,)
    ).fetchone()

    if not link:

        conn.close()
        return "Link tidak ditemukan"

    conn.execute(
        """
        UPDATE links
        SET clicks = clicks + 1
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(link["url"])


@app.route("/contact", methods=["GET", "POST"])
def contact_page():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        company = request.form.get("company", "")
        message = request.form["message"]

        try:
            msg = MIMEMultipart()
            msg["From"] = GMAIL_EMAIL
            msg["To"] = GMAIL_EMAIL
            msg["Subject"] = f"Pesan Baru dari {name}"

            body = f"Nama: {name}\n\nEmail: {email}\n\nCompany: {company}\n\nPesan:\n{message}"
            msg.attach(MIMEText(body, "plain"))

            # --- CUKUP GANTI BARIS YANG INI SAJA ---
            # Kita ganti smtplib.SMTP biasa menjadi SMTP_SSL dan portnya ke 465
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            server.login(GMAIL_EMAIL, GMAIL_APP_PASSWORD)
            server.send_message(msg)
            server.quit()

            return render_template("contact_success.html")

        except Exception as e:
            return f"Error: {e}"

    return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)

  