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
                  ("capois", "liberty1803", "general"))
    c.execute("SELECT * FROM users WHERE username='dessalines'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ("dessalines", "v3rt13r3s_3mp!", "empereur"))
    conn.commit()
    conn.close()

init_db()

# ─── Battle Reports ───────────────────────────────────────────────────────────

BATTLE_REPORTS = {
    "1": {
        "title": "Rapport I — Préparatifs de la Bataille",
        "date": "17 novembre 1803",
        "content": (
            "Les troupes haïtiennes, sous le commandement du général Jean-Jacques Dessalines, "
            "se positionnent stratégiquement autour de la plaine de Vertières. "
            "L'armée indigène compte environ 27 000 hommes, déterminés à en finir avec l'occupation française. "
            "Les généraux Capois-La-Mort, Gabart et Clervaux reçoivent leurs ordres d'attaque."
        ),
        "flag": None
    },
    "2": {
        "title": "Rapport II — L'Assaut de Capois-La-Mort",
        "date": "18 novembre 1803 — 10h00",
        "content": (
            "Le général François Capois, dit 'Capois-La-Mort', lance une charge héroïque contre "
            "les fortifications françaises du fort Vertières. Son cheval est abattu sous lui — il continue à pied, "
            "son chapeau emporté par une balle. Sa bravoure est telle que le général français Rochambeau "
            "ordonne un cessez-le-feu temporaire pour saluer son courage. "
            "Le cri de Capois résonne sur le champ de bataille : 'En avant ! En avant !'"
        ),
        "flag": None
    },
    "3": {
        "title": "Rapport III — La Percée Décisive",
        "date": "18 novembre 1803 — 14h30",
        "content": (
            "Après des heures de combat acharné, les troupes haïtiennes percent les lignes françaises. "
            "L'artillerie ennemie est neutralisée. Les soldats de Dessalines envahissent les positions "
            "du général Rochambeau. La supériorité numérique et la détermination des insurgés "
            "prennent définitivement le dessus. La victoire est à portée de main. "
            "Les Français demandent à négocier leur reddition."
        ),
        "flag": None
    },
    "4": {
        "title": "Rapport IV — La Capitulation Française",
        "date": "18 novembre 1803 — 18h00",
        "content": (
            "Rochambeau, acculé, envoie un émissaire pour négocier les termes de la reddition. "
            "Il accepte d'évacuer Saint-Domingue sous 10 jours avec ses troupes restantes. "
            "La nouvelle de la capitulation se répand comme une traînée de poudre parmi les insurgés. "
            "Les tambours résonnent dans toute la plaine — la victoire est consommée."
        ),
        "flag": None
    },
    "5": {
        "title": "Rapport V — Le Serment des Généraux",
        "date": "19 novembre 1803",
        "content": (
            "Au lendemain de la victoire, Dessalines réunit ses généraux pour préparer la proclamation "
            "d'indépendance. Capois-La-Mort, Pétion, Christophe et Clervaux prêtent serment de ne jamais "
            "céder ce territoire à aucune puissance coloniale. "
            "La date du 1er janvier 1804 est choisie pour la proclamation solennelle."
        ),
        "flag": None
    },
    "23": {
        "title": "Rapport XXIII — Archives Secrètes [ULTRA CLASSIFIÉ]",
        "date": "1er janvier 1804 — Gonaïves",
        "content": (
            "Jean-Jacques Dessalines proclame officiellement l'indépendance de la nation. "
            "Le nom Saint-Domingue est effacé à jamais — la nouvelle nation s'appellera Haïti, "
            "du nom taïno original de l'île, terre des hautes montagnes. "
            "Ce document constitue l'acte de naissance de la première République Noire libre du monde."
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
    # Credentials encodés en base64
    encoded = "IyBGaWNoaWVyIGRlIGNvbmZpZ3VyYXRpb24g4oCUIE5FIFBBUyBFWFBPU0VSCiMgQ3LDqcOpIHBhciBsIGVxdWlwZSBzw6ljdXJpdMOpIOKAlCBPcMOpcmF0aW9uIExpYmVydMOpCgp1c2VybmFtZTogY2Fwb2lzCnBhc3N3b3JkOiBsaWJlcnR5MTgwMwpyb2xlOiBnZW5lcmFsCgojIE5vdGU6IGxlIHBhbmVsIGVzdCBhY2Nlc3NpYmxlIHZpYSAvZGFzaGJvYXJk"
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
            error = "Identifiants incorrects. Vérifiez votre nom d'utilisateur et mot de passe."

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

    if role != "empereur":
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
    print("=== ERREUR 500 ===")
    print(tb)
    return f"<pre style='color:red;padding:20px'><b>ERREUR DÉTAILLÉE:</b>\n\n{tb}</pre>", 500