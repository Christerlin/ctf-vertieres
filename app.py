from flask import Flask, render_template, request, redirect, url_for, jsonify, make_response, send_from_directory
import sqlite3
import jwt
import datetime
import os
import traceback

app = Flask(__name__)
SECRET_KEY = "vertieres1803"  # Intentionally weak secret for CTF
DB_PATH = "/tmp/users.db"

# ─── Database Setup ──────────────────────────────────────────────────────────

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)
    c.execute("SELECT * FROM users WHERE username='capois'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ("capois", "liberty1803", "soldier"))
    c.execute("SELECT * FROM users WHERE username='dessalines'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ("dessalines", "v3rt13r3s_3mp!", "emperor"))
    conn.commit()
    conn.close()

# ─── Battle Reports ───────────────────────────────────────────────────────────

BATTLE_REPORTS = {
    "1": {
        "title": "Report I — Battle Preparations",
        "date": "November 17, 1803",
        "content": (
            "Haitian troops, under the command of General Jean-Jacques Dessalines, "
            "strategically position themselves around the plain of Vertières. "
            "The indigenous army counts approximately 27,000 men, determined to end the French occupation. "
            "Generals Capois-La-Mort, Gabart and Clervaux receive their attack orders."
        ),
        "flag": None
    },
    "2": {
        "title": "Report II — The Charge of Capois-La-Mort",
        "date": "November 18, 1803 — 10:00 AM",
        "content": (
            "General François Capois, known as 'Capois-La-Mort', launches a heroic charge against "
            "the French fortifications at Fort Vertières. His horse is shot down beneath him — he continues on foot, "
            "his hat blown off by a bullet. His bravery is such that French General Rochambeau "
            "orders a temporary ceasefire to salute his courage. "
            "Capois' cry echoes across the battlefield: 'Forward! Forward!'"
        ),
        "flag": None
    },
    "3": {
        "title": "Report III — The Decisive Breakthrough",
        "date": "November 18, 1803 — 2:30 PM",
        "content": (
            "After hours of fierce combat, Haitian troops break through the French lines. "
            "The enemy artillery is neutralized. Dessalines' soldiers overrun "
            "General Rochambeau's positions. The numerical superiority and determination of the insurgents "
            "definitively takes the upper hand. Victory is within reach. "
            "The French request to negotiate their surrender."
        ),
        "flag": None
    },
    "4": {
        "title": "Report IV — The French Capitulation",
        "date": "November 18, 1803 — 6:00 PM",
        "content": (
            "Rochambeau, cornered, sends an envoy to negotiate the terms of surrender. "
            "He agrees to evacuate Saint-Domingue within 10 days with his remaining troops. "
            "The news of the capitulation spreads like wildfire among the insurgents. "
            "Drums resound across the entire plain — victory is complete."
        ),
        "flag": None
    },
    "5": {
        "title": "Report V — The Generals' Oath",
        "date": "November 19, 1803",
        "content": (
            "In the aftermath of victory, Dessalines gathers his generals to prepare the proclamation "
            "of independence. Capois-La-Mort, Pétion, Christophe and Clervaux swear never to "
            "surrender this territory to any colonial power. "
            "January 1st, 1804 is chosen as the date for the solemn proclamation."
        ),
        "flag": None
    },
    "23": {
        "title": "Report XXIII — Secret Archives [ULTRA CLASSIFIED]",
        "date": "January 1st, 1804 — Gonaïves",
        "content": (
            "Jean-Jacques Dessalines officially proclaims the independence of the nation. "
            "The name Saint-Domingue is erased forever — the new nation shall be called Haiti, "
            "from the original Taino name of the island, land of high mountains. "
            "This document constitutes the birth certificate of the first free Black Republic in the world."
        ),
        "flag": "CTF{vertieres_victory_1803}"
    }
}

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/robots.txt")
def robots():
    response = make_response("User-agent: *\nDisallow: /secret/\n")
    response.headers["Content-Type"] = "text/plain"
    return response

@app.route("/secret/")
def secret_dir():
    return render_template("secret_dir.html")

@app.route("/secret/credentials.txt")
def secret_credentials():
    # Credentials encoded in base64
    encoded = "IyBDb25maWd1cmF0aW9uIGZpbGUg4oCUIERPIE5PVCBFWFBPU0UKIyBDcmVhdGVkIGJ5IHRoZSBzZWN1cml0eSB0ZWFtIOKAlCBPcGVyYXRpb24gTGliZXJ0eQoKdXNlcm5hbWU6IGNhcG9pcwpwYXNzd29yZDogbGliZXJ0eTE4MDMKcm9sZTogc29sZGllcgoKIyBOb3RlOiB0aGUgZGFzaGJvYXJkIGlzIGFjY2Vzc2libGUgdmlhIC9kYXNoYm9hcmQ="
    response = make_response(encoded)
    response.headers["Content-Type"] = "text/plain"
    return response

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            payload = {
                "username": user[1],
                "role": user[3],
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2),
                "iat": datetime.datetime.utcnow()
            }
            token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
            resp = make_response(redirect(url_for("dashboard")))
            resp.set_cookie("token", token, httponly=False)
            return resp
        else:
            error = "Invalid credentials. Please check your username and password."

    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    token = request.cookies.get("token")
    if not token:
        return redirect(url_for("login"))
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256", "none"])
        return render_template("dashboard.html", username=payload.get("username"), role=payload.get("role"))
    except jwt.ExpiredSignatureError:
        return redirect(url_for("login"))
    except Exception:
        return redirect(url_for("login"))

@app.route("/battle-report")
def battle_report():
    token = request.cookies.get("token")
    if not token:
        return redirect(url_for("login"))
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256", "none"])
    except Exception:
        return redirect(url_for("login"))

    role = payload.get("role")
    report_id = request.args.get("id", "1")

    if role != "emperor":
        resp = make_response(render_template("unauthorized.html", username=payload.get("username")))
        resp.headers["X-Debug-Token"] = SECRET_KEY
        return resp

    report = BATTLE_REPORTS.get(report_id)
    if not report:
        return render_template("report.html",
                               username=payload.get("username"),
                               role=role,
                               report=None,
                               report_id=report_id,
                               total=len(BATTLE_REPORTS))

    return render_template("report.html",
                           username=payload.get("username"),
                           role=role,
                           report=report,
                           report_id=report_id,
                           total=len(BATTLE_REPORTS))

@app.route("/logout")
def logout():
    resp = make_response(redirect(url_for("index")))
    resp.delete_cookie("token")
    return resp

# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)

@app.errorhandler(500)
def internal_error(e):
    tb = traceback.format_exc()
    print("=== ERROR 500 ===")
    print(tb)
    return f"<pre style='color:red;padding:20px'><b>ERROR DETAILS:</b>\n\n{tb}</pre>", 500