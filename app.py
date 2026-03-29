"""
Resume Builder - Flask Backend
Covers syllabus topics:
 Unit 1-2 : Python data types, OOP (classes, encapsulation, inheritance)
 Unit 3   : SQLite DB connectivity, CRUD operations
 Unit 4   : Flask routing, HTTP methods, templates, sessions, exceptions
 Unit 6   : RESTful API (GET, POST, PUT, DELETE, HTTP status codes)
"""

import sqlite3, hashlib, json, os
from functools import wraps
from flask import Flask, request, jsonify, session, render_template

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "resume-builder-dev-key")

# ── Unit 3: DB path (Vercel uses /tmp for writable storage) ────────────────
DB = os.environ.get("DB_PATH", "resume.db")


# ── Unit 2 OOP: DatabaseManager class (encapsulation) ─────────────────────
class DatabaseManager:
    def __init__(self, path):
        self.path = path

    def _conn(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def run(self, sql, params=()):
        with self._conn() as c:
            cur = c.execute(sql, params)
            c.commit()
            return cur

    def one(self, sql, params=()):
        with self._conn() as c:
            row = c.execute(sql, params).fetchone()
            return dict(row) if row else None

    def all(self, sql, params=()):
        with self._conn() as c:
            return [dict(r) for r in c.execute(sql, params).fetchall()]


# ── Unit 2 OOP: Model classes (abstraction) ────────────────────────────────
class UserModel:
    def __init__(self, db):
        self.db = db

    def init_table(self):
        self.db.run("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )""")

    def _hash(self, pw):
        return hashlib.sha256(pw.encode()).hexdigest()

    def create(self, name, email, pw):
        try:
            self.db.run("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                        (name, email, self._hash(pw)))
            return True, "ok"
        except sqlite3.IntegrityError:
            return False, "Email already registered"

    def authenticate(self, email, pw):
        return self.db.one("SELECT * FROM users WHERE email=? AND password=?",
                           (email, self._hash(pw)))


class ResumeModel:
    def __init__(self, db):
        self.db = db

    def init_table(self):
        self.db.run("""CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            data TEXT DEFAULT '{}',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")

    def create(self, user_id, title):
        cur = self.db.run("INSERT INTO resumes(user_id,title,data) VALUES(?,?,?)",
                          (user_id, title, "{}"))
        return self.get(cur.lastrowid, user_id)

    def all(self, user_id):
        return self.db.all(
            "SELECT id,title,updated_at FROM resumes WHERE user_id=? ORDER BY updated_at DESC",
            (user_id,))

    def get(self, rid, user_id):
        row = self.db.one("SELECT * FROM resumes WHERE id=? AND user_id=?", (rid, user_id))
        if row:
            row["data"] = json.loads(row["data"] or "{}")
        return row

    def update(self, rid, user_id, title, data):
        self.db.run("""UPDATE resumes SET title=?, data=?,
                       updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=?""",
                    (title, json.dumps(data), rid, user_id))
        return self.get(rid, user_id)

    def delete(self, rid, user_id):
        cur = self.db.run("DELETE FROM resumes WHERE id=? AND user_id=?", (rid, user_id))
        return cur.rowcount > 0


# ── initialise ─────────────────────────────────────────────────────────────
db         = DatabaseManager(DB)
users      = UserModel(db)
resumes    = ResumeModel(db)
users.init_table()
resumes.init_table()


# ── Unit 4: Auth decorator ─────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return wrapper


# ── Unit 4: Serve frontend ─────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")


# ── Unit 6: Auth REST endpoints ────────────────────────────────────────────
@app.route("/api/register", methods=["POST"])
def register():
    d = request.get_json() or {}
    name, email, pw = d.get("name",""), d.get("email",""), d.get("password","")
    if not all([name, email, pw]):
        return jsonify({"error": "All fields required"}), 400
    ok, msg = users.create(name, email, pw)
    if not ok:
        return jsonify({"error": msg}), 409
    u = users.authenticate(email, pw)
    session["user_id"] = u["id"]
    session["user_name"] = u["name"]
    return jsonify({"id": u["id"], "name": u["name"]}), 201


@app.route("/api/login", methods=["POST"])
def login():
    d = request.get_json() or {}
    u = users.authenticate(d.get("email",""), d.get("password",""))
    if not u:
        return jsonify({"error": "Invalid credentials"}), 401
    session["user_id"] = u["id"]
    session["user_name"] = u["name"]
    return jsonify({"id": u["id"], "name": u["name"]}), 200


@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200


@app.route("/api/me")
def me():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in"}), 401
    return jsonify({"id": session["user_id"], "name": session["user_name"]}), 200


# ── Unit 6: Resume REST CRUD ───────────────────────────────────────────────
@app.route("/api/resumes", methods=["GET"])
@login_required
def list_resumes():
    return jsonify(resumes.all(session["user_id"])), 200


@app.route("/api/resumes", methods=["POST"])
@login_required
def create_resume():
    d = request.get_json() or {}
    r = resumes.create(session["user_id"], d.get("title", "Untitled Resume"))
    return jsonify(r), 201


@app.route("/api/resumes/<int:rid>", methods=["GET"])
@login_required
def get_resume(rid):
    r = resumes.get(rid, session["user_id"])
    return (jsonify(r), 200) if r else (jsonify({"error": "Not found"}), 404)


@app.route("/api/resumes/<int:rid>", methods=["PUT"])
@login_required
def update_resume(rid):
    d = request.get_json() or {}
    r = resumes.update(rid, session["user_id"], d.get("title", "Untitled"), d.get("data", {}))
    return (jsonify(r), 200) if r else (jsonify({"error": "Not found"}), 404)


@app.route("/api/resumes/<int:rid>", methods=["DELETE"])
@login_required
def delete_resume(rid):
    ok = resumes.delete(rid, session["user_id"])
    return (jsonify({"message": "Deleted"}), 200) if ok else (jsonify({"error": "Not found"}), 404)


# ── Unit 2: Exception handlers ─────────────────────────────────────────────
@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(_):
    return jsonify({"error": "Server error"}), 500


if __name__ == "__main__":
    app.run(debug=True)
