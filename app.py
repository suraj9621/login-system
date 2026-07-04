import sqlite3
from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = "mysecretkey"


# ---------------- DATABASE ----------------

def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT NOT NULL,
        email TEXT NOT NULL,
        password TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


# ---------------- REGISTER PAGE ----------------

@app.route("/")
def register():
    return render_template("register.html")


# ---------------- LOGIN PAGE ----------------

@app.route("/login")
def login():
    return render_template("login.html")


# ---------------- REGISTER USER ----------------

@app.route("/register", methods=["GET", "POST"])
def register_user():

    fullname = request.form["fullname"]
    email = request.form["email"]
    password = request.form["password"]

    if not fullname or not email or not password:
        return "Please fill all fields."

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Email check
    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()

    if user:
        conn.close()
        return "Email already registered."

    # Insert user
    cursor.execute(
        "INSERT INTO users(fullname,email,password) VALUES(?,?,?)",
        (fullname, email, password)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("login"))


# ---------------- LOGIN USER ----------------

@app.route("/login", methods=["POST"])
def login_user():

    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:
        session["user"] = user[1]
        return redirect(url_for("dashboard"))

    return "Invalid Email or Password"


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        name=session["user"],
        total_users=total_users
    )

@app.route("/profile")
def profile():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT fullname,email FROM users WHERE fullname=?",
        (session["user"],)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template(
        "profile.html",
        name=user[0],
        email=user[1]
    )

@app.route("/update_profile", methods=["POST"])
def update_profile():

    if "user" not in session:
        return redirect(url_for("login"))

    fullname = request.form["fullname"]
    email = request.form["email"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET fullname=?, email=?
        WHERE fullname=?
        """,
        (fullname, email, session["user"])
    )

    conn.commit()
    conn.close()

    session["user"] = fullname

    return redirect(url_for("profile"))
# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# ---------------- START ----------------

create_database()

if __name__ == "__main__":
    app.run(debug=True)