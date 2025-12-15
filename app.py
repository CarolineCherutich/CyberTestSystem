from flask import Flask, render_template, request, redirect, session, url_for
import pymysql
import bcrypt
import bleach
import logging
from logging.handlers import RotatingFileHandler

app = Flask(__name__)
app.secret_key = "change_this_in_production"

app = Flask(__name__)
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response
app.secret_key = "change_this_in_production"

# ---------------- LOGGING ----------------
handler = RotatingFileHandler("error.log", maxBytes=10000, backupCount=1)
handler.setLevel(logging.INFO)
app.logger.addHandler(handler)

# ---------------- DATABASE ----------------
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="",
        database="cybertestsystem"
    )

# ---------------- ROUTES ----------------
@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        db.close()

        if user and bcrypt.checkpw(password.encode(), user[2].encode()):
            session.clear()
            session["user_id"] = user[0]
            session["userrole"] = user[3]
            app.logger.info(f"Successful login for {email}")
            return redirect("/")
        else:
            app.logger.error(f"Failed login attempt for {email}")
            return render_template("signin.html", message="Invalid credentials")

    return render_template("signin.html")


@app.route("/")
def home():
    if "userrole" not in session:
        return redirect("/signin")
    return render_template("home.html")


@app.route("/add", methods=["GET", "POST"])
def add():
    if "userrole" not in session or session["userrole"] != "user":
        return redirect("/signin")

    if request.method == "POST":
        title = request.form.get("message_title")
        body = request.form.get("message_body")

        # Input validation
        if not title or not body:
            return render_template("add.html", success="All fields are required")

        # Sanitisation
        title = bleach.clean(title)
        body = bleach.clean(body)

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO messages (message_title, message_body) VALUES (%s, %s)",
            (title, body)
        )
        db.commit()
        db.close()

        return render_template("add.html", success="Message added successfully")

    return render_template("add.html")


@app.route("/view")
def view():
    if "userrole" not in session or session["userrole"] != "admin":
        return redirect("/signin")

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM messages")
    messages = cursor.fetchall()
    db.close()

    return render_template("view.html", messages=messages)

@app.route("/signout")
def signout():
    session.clear()
    return redirect("/signin")


if __name__ == "__main__":
    app.run(debug=False)
