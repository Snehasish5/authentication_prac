from flask import Flask, render_template, request, redirect, url_for, session, flash
import random
import smtplib
import sqlite3
from email.message import EmailMessage
import os
from sqlite3 import IntegrityError

app = Flask(__name__)
app.secret_key = "supersecretkey"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "users.db")

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

def send_otp_email(receiver_email, otp):
    sender_email = "snehasish22005@gmail.com"
    sender_password = "ehpnuwwugivydcnj"

    msg = EmailMessage()
    msg["Subject"] = "Email Verification OTP"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content(f"Your OTP is {otp}")

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
            print("OTP SENT TO:", receiver_email)

    except Exception as e:
        print("EMAIL ERROR:", e)

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()

        if user:
            session["user"] = email
            return redirect(url_for("dashboard"))

        flash("Invalid email or password", "error")
        return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()
        existing_user = conn.execute(
            "SELECT 1 FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        conn.close()

        if existing_user:
            flash("Email already registered. Please login.", "error")
            return redirect(url_for("register"))

        otp = random.randint(100000, 999999)

        session["pending_user"] = {
            "email": email,
            "password": password
        }
        session["otp"] = str(otp)

        send_otp_email(email, otp)
        return redirect(url_for("verify_otp"))

    return render_template("register.html")

@app.route("/verification", methods=["GET", "POST"])
def verify_otp():
    if "otp" not in session or "pending_user" not in session:
        return redirect(url_for("register"))

    if request.method == "POST":
        entered_otp = request.form["otp"].strip()

        if entered_otp == session["otp"]:
            user = session["pending_user"]

            try:
                conn = get_db_connection()
                conn.execute(
                    "INSERT INTO users (email, password) VALUES (?, ?)",
                    (user["email"], user["password"])
                )
                conn.commit()
                conn.close()

                session.clear()
                flash("Registration successful. Please login.", "success")
                return redirect(url_for("login"))

            except IntegrityError:
                session.clear()
                flash("Email already registered. Please login.", "error")
                return redirect(url_for("register"))

        flash("Invalid OTP. Please try again.", "error")
        return redirect(url_for("verify_otp"))

    return render_template("verification.html")

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"].strip().lower()

        conn = get_db_connection()
        user = conn.execute(
            "SELECT email FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        conn.close()

        if not user:
            flash("Email not registered.", "error")
            return redirect(url_for("forgot_password"))

        otp = random.randint(100000, 999999)
        session["forgot_otp"] = str(otp)
        session["forgot_email"] = email

        send_otp_email(email, otp)
        flash("OTP sent to your email.", "success")
        return redirect(url_for("forgot_verify"))

    return render_template("forgot_password.html")

@app.route("/forgot-verification", methods=["GET", "POST"])
def forgot_verify():

    if "forgot_otp" not in session:
        flash("Session expired. Please try again.", "error")
        return redirect(url_for("forgot_password"))

    if request.method == "POST":
        entered_otp = request.form.get("otp")

        # 🔒 SAFETY CHECK
        if not entered_otp:
            flash("Please enter the OTP.", "error")
            return redirect(url_for("forgot_verify"))

        if entered_otp.strip() == session["forgot_otp"]:
            return redirect(url_for("reset_password"))

        flash("Invalid OTP. Please try again.", "error")
        return redirect(url_for("forgot_verify"))

    return render_template("forgot_verify.html")

@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if "forgot_email" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        new_password = request.form["password"]
        confirm = request.form["confirm_password"]

        if new_password != confirm:
            flash("Passwords do not match.", "error")
            return redirect(url_for("reset_password"))

        conn = get_db_connection()
        conn.execute(
            "UPDATE users SET password=? WHERE email=?",
            (new_password, session["forgot_email"])
        )
        conn.commit()
        conn.close()

        session.pop("forgot_otp", None)
        session.pop("forgot_email", None)

        flash("Password updated successfully. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html")

# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["user"])

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
