from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-for-production")
DB_PATH = os.path.join(app.instance_path, "ev_finder.db")
os.makedirs(app.instance_path, exist_ok=True)

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user')""")
        con.execute("""CREATE TABLE IF NOT EXISTS stations(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, address TEXT NOT NULL,
            lat REAL NOT NULL, lng REAL NOT NULL,
            charger TEXT NOT NULL, power_kw REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'Available',
            price REAL NOT NULL DEFAULT 15, hours TEXT NOT NULL DEFAULT 'Open 24 hours')""")
        count = con.execute("SELECT COUNT(*) FROM stations").fetchone()[0]
        if count == 0:
            sample = [
                ("Demo Charge Point - Colachel", "Colachel, Tamil Nadu", 8.1765, 77.2588, "CCS2", 30, "Available", 18, "Open 24 hours"),
                ("Demo EV Hub - Nagercoil", "Nagercoil, Tamil Nadu", 8.1833, 77.4119, "Type 2", 22, "Busy", 16, "6:00 AM - 10:00 PM"),
                ("Demo Fast Charger - Kanyakumari", "Kanyakumari, Tamil Nadu", 8.0883, 77.5385, "CCS2", 50, "Available", 20, "Open 24 hours"),
                ("Demo Station - Marthandam", "Marthandam, Tamil Nadu", 8.3040, 77.2180, "Type 2", 7, "Unavailable", 14, "7:00 AM - 9:00 PM"),
            ]
            con.executemany("""INSERT INTO stations(name,address,lat,lng,charger,power_kw,status,price,hours)
                VALUES(?,?,?,?,?,?,?,?,?)""", sample)
        # Local demo admin account; change password before any real deployment.
        admin = con.execute("SELECT id FROM users WHERE email=?", ("admin@evfinder.local",)).fetchone()
        if not admin:
            con.execute("INSERT INTO users(name,email,password,role) VALUES(?,?,?,?)",
                ("Demo Admin", "admin@evfinder.local", generate_password_hash("Admin123!"), "admin"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
            return render_template("register.html")
        try:
            with db() as con:
                con.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                    (name, email, generate_password_hash(password)))
            flash("Account created. Please sign in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", name=session.get("name"), role=session.get("role"))

@app.route("/api/stations")
@login_required
def stations_api():
    with db() as con:
        rows = con.execute("SELECT * FROM stations ORDER BY name").fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/stations", methods=["POST"])
@login_required
def add_station():
    if session.get("role") != "admin":
        return jsonify({"error": "Admin access required"}), 403
    data = request.get_json(silent=True) or {}
    required = ["name", "address", "lat", "lng", "charger", "power_kw"]
    if any(data.get(k) in (None, "") for k in required):
        return jsonify({"error": "Please complete all required fields."}), 400
    try:
        with db() as con:
            cur = con.execute("""INSERT INTO stations(name,address,lat,lng,charger,power_kw,status,price,hours)
                VALUES(?,?,?,?,?,?,?,?,?)""",
                (str(data["name"]), str(data["address"]), float(data["lat"]), float(data["lng"]),
                 str(data["charger"]), float(data["power_kw"]), str(data.get("status","Available")),
                 float(data.get("price",15)), str(data.get("hours","Open 24 hours"))))
            station_id = cur.lastrowid
        return jsonify({"ok": True, "id": station_id})
    except (ValueError, TypeError):
        return jsonify({"error": "Latitude, longitude, power and price must be numbers."}), 400

@app.route("/admin")
@login_required
def admin():
    if session.get("role") != "admin":
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard"))
    return render_template("admin.html", name=session.get("name"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
