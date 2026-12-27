import os, sqlite3, secrets
from flask import Flask, request, session, redirect, send_from_directory, g, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
DB = os.path.join(app.root_path, "campusora.db")
PAGES = os.path.join(app.root_path, "templates")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT);
CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY, user_id INTEGER, subject TEXT,
  attended INTEGER DEFAULT 0, total INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS assignments(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT,
  subject TEXT, due TEXT, done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS timetable(id INTEGER PRIMARY KEY, user_id INTEGER, day TEXT,
  time TEXT, subject TEXT, room TEXT);
"""
# table: (form fields, sorting)
TABLES = {
    "attendance": (["subject"], "id"),
    "assignments": (["title", "subject", "due"], "done, due"),
    "timetable": (["day", "time", "subject", "room"], "time"),
}
ANSWERS = {
    "dbms": "DBMS data ko store, manage aur retrieve karne wala software hai.",
    "normalization": "Normalization data redundancy kam karne ke liye tables ko organize karta hai.",
    "oop": "OOP ke 4 pillars: Encapsulation, Abstraction, Inheritance, Polymorphism.",
    "stack": "Stack LIFO (Last In, First Out) data structure hai.",
    "queue": "Queue FIFO (First In, First Out) data structure hai.",
    "flask": "Flask Python ka lightweight web framework hai.",
}

with sqlite3.connect(DB) as con:
    con.executescript(SCHEMA)

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(_):
    if "db" in g:
        g.db.close()

def run(sql, *args):
    cursor = db().execute(sql, args)
    rows = cursor.fetchall()
    db().commit()
    return rows

@app.before_request
def guard():
    if request.method == "POST" and not request.is_json:
        abort(400)
    public = ("/login", "/register", "/api/login", "/api/register")
    if "uid" not in session and request.path not in public and not request.path.startswith("/static/"):
        if request.path.startswith("/api/"):
            return {"error": "Login karein"}, 401
        return redirect("/login")

@app.get("/")
def home():
    return send_from_directory(PAGES, "dashboard.html")

@app.get("/<page>")
def pages(page):
    if page in ("login", "register"):
        return send_from_directory(PAGES, "auth.html")
    return send_from_directory(PAGES, page + ".html")

@app.post("/api/register")
def register():
    data = request.get_json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    if not name or not email or len(password) < 6:
        return {"error": "Sab fields bharein, password 6+ characters ka ho."}, 400
    try:
        run("INSERT INTO users(name,email,password) VALUES(?,?,?)",
            name, email, generate_password_hash(password))
    except sqlite3.IntegrityError:
        return {"error": "Ye email pehle se registered hai."}, 400
    return {"ok": True}

@app.post("/api/login")
def login():
    data = request.get_json()
    rows = run("SELECT * FROM users WHERE email=?", data.get("email", "").strip().lower())
    if not rows or not check_password_hash(rows[0]["password"], data.get("password", "")):
        return {"error": "Email ya password galat hai."}, 400
    session.clear()
    session["uid"], session["name"] = rows[0]["id"], rows[0]["name"]
    return {"ok": True}

@app.post("/api/logout")
def logout():
    session.clear()
    return {"ok": True}

@app.get("/api/me")
def me():
    return {"name": session["name"]}

@app.route("/api/<table>", methods=["GET", "POST"])
def items(table):
    if table not in TABLES:
        abort(404)
    fields, order = TABLES[table]
    if request.method == "POST":
        data = request.get_json()
        values = [str(data.get(f, "")).strip() for f in fields]
        if any(not v for f, v in zip(fields, values) if f != "room"):
            return {"error": "Sab zaroori fields bharein."}, 400
        marks = ",".join("?" * (len(fields) + 1))
        run(f"INSERT INTO {table}(user_id,{','.join(fields)}) VALUES({marks})", session["uid"], *values)
    rows = run(f"SELECT * FROM {table} WHERE user_id=? ORDER BY {order}", session["uid"])
    return [dict(r) for r in rows]

@app.post("/api/<table>/<int:item_id>")
def change(table, item_id):
    action = request.get_json().get("action")
    if table not in TABLES:
        abort(404)
    where = "WHERE id=? AND user_id=?"
    if action == "delete":
        run(f"DELETE FROM {table} {where}", item_id, session["uid"])
    elif table == "attendance" and action in ("present", "absent"):
        run(f"UPDATE attendance SET attended=attended+?, total=total+1 {where}",
            int(action == "present"), item_id, session["uid"])
    elif table == "assignments" and action == "toggle":
        run(f"UPDATE assignments SET done=1-done {where}", item_id, session["uid"])
    return {"ok": True}

@app.get("/api/assistant")
def assistant():
    q = request.args.get("q", "").lower()
    answer = next((a for k, a in ANSWERS.items() if k in q), None)
    return {"answer": answer or "Jawab nahi mila. Topics: " + ", ".join(ANSWERS)}

if __name__ == "__main__":
    app.run()