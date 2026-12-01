"""
VulnLab - a deliberately vulnerable practice website.
Developed by Getachew.

!! FOR YOUR OWN LOCAL LAB ONLY !!
- Runs on 127.0.0.1 (your own computer). Never put it on the internet.
- All data is fake.
- Each weakness is marked with VULN (the bad code) and FIX (the safe code).
  After you exploit one, switch to the FIX version and test again.

Run:   pip install flask
       python app.py
Open:  http://127.0.0.1:5000
Photo: put your picture at  static/getachew.jpg
"""
import os
import sqlite3
from flask import Flask, request, redirect, session

app = Flask(__name__)
app.secret_key = "123456"  # VULN: weak secret key (session cookies can be forged)
DB = os.path.join(os.path.dirname(__file__), "lab.db")


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    conn.executescript(
        """
        DROP TABLE IF EXISTS users;
        DROP TABLE IF EXISTS comments;
        CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password TEXT,
                           role TEXT, balance INTEGER, note TEXT);
        CREATE TABLE comments(id INTEGER PRIMARY KEY, author TEXT, body TEXT);
        INSERT INTO users(username,password,role,balance,note) VALUES
          ('admin','admin123','admin',999999,'Admin account (fake)'),
          ('getachew','pass1234','user',5000,'My own test account'),
          ('abebe','abebe1','user',1200,'Fake customer'),
          ('almaz','almaz2026','user',800,'Fake customer');
        INSERT INTO comments(author,body) VALUES ('getachew','Welcome to my lab!');
        """
    )
    conn.commit()
    conn.close()
    os.makedirs(FILES_DIR, exist_ok=True)
    with open(os.path.join(FILES_DIR, "welcome.txt"), "w", encoding="utf-8") as fh:
        fh.write("Welcome to VulnLab. This is a public file.\n")


CSS = """
body{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;color:#1c2b2a;background:#f6f8f7}
header{background:#0f4c47;color:#fff;padding:14px 24px}
header a{color:#cfe9e5;margin-right:16px;text-decoration:none}
header b{margin-right:24px;font-size:1.1rem}
main{max-width:720px;margin:28px auto;padding:0 20px}
input,textarea{padding:8px;margin:4px 0;width:100%;box-sizing:border-box;font:inherit}
button{padding:8px 16px;background:#0f4c47;color:#fff;border:0;font:inherit;cursor:pointer}
.err{color:#a11;background:#fdeaea;padding:8px}
.box{background:#fff;border:1px solid #d5dedb;padding:12px 16px;margin:10px 0}
footer{text-align:center;color:#5b6b69;padding:24px;font-size:.9rem}
img.me{width:140px;height:140px;object-fit:cover;border-radius:50%}
"""


def page(title, body):
    who = session.get("user")
    auth = (f'<a href="/logout">Logout ({who})</a>' if who else '<a href="/login">Login</a>')
    return f"""<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} - VulnLab</title><style>{CSS}</style></head><body>
<header><b>VulnLab</b><a href="/">Home</a><a href="/search">Search</a>
<a href="/guestbook">Guestbook</a><a href="/profile?id=2">Profile</a>
<a href="/upload">Upload</a><a href="/download?file=welcome.txt">Files</a>
<a href="/about">About</a>{auth}</header>
<main>{body}</main>
<footer>Practice site, local use only. Developed by Getachew.</footer>
</body></html>"""


@app.route("/")
def home():
    return page("Home", """<h1>VulnLab</h1>
<p>A practice site with built-in weaknesses. Find them, exploit them in your
own lab, then fix them.</p>
<div class="box"><b>Login</b>: try to get in without the password.</div>
<div class="box"><b>Search</b>: what happens to the text you type?</div>
<div class="box"><b>Guestbook</b>: what happens to saved comments?</div>
<div class="box"><b>Profile</b>: can you see other people's accounts?</div>
<div class="box"><b>Upload</b>: what kinds of files does it accept?</div>
<div class="box"><b>Files</b>: can you read a file you were not given?</div>""")


# ---------- 1. Login: SQL injection ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")
        # VULN: user input is pasted directly into the SQL query
        query = f"SELECT * FROM users WHERE username='{u}' AND password='{p}'"
        # FIX: use a parameterized query (and store hashed passwords):
        # row = db().execute("SELECT * FROM users WHERE username=? AND password=?", (u, p)).fetchone()
        try:
            row = db().execute(query).fetchone()
        except Exception as e:
            # VULN: shows the raw database error to the user (information leak)
            return page("Login", f'<div class="err">Error: {e}<br>Query: {query}</div>')
        if row:
            session["user"] = row["username"]
            session["id"] = row["id"]
            return redirect(f"/profile?id={row['id']}")
        msg = '<div class="err">Wrong username or password.</div>'
    return page("Login", f"""<h2>Login</h2>{msg}
<form method="post">Username<input name="username">
Password<input name="password" type="password"><button>Log in</button></form>
<p>Test account: getachew / pass1234</p>""")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- 2. Search: reflected XSS ----------
@app.route("/search")
def search():
    q = request.args.get("q", "")
    result = ""
    if q:
        # VULN: user input is placed in the page without escaping
        # FIX: from markupsafe import escape  ->  escape(q)
        result = f'<div class="box">No results for: {q}</div>'
    return page("Search", f"""<h2>Search</h2>
<form method="get"><input name="q" value="" placeholder="Search accounts"><button>Search</button></form>{result}""")


# ---------- 3. Guestbook: stored XSS ----------
@app.route("/guestbook", methods=["GET", "POST"])
def guestbook():
    conn = db()
    if request.method == "POST":
        author = session.get("user", "guest")
        body = request.form.get("body", "")
        conn.execute("INSERT INTO comments(author,body) VALUES (?,?)", (author, body))
        conn.commit()
        return redirect("/guestbook")
    rows = conn.execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
    # VULN: saved comments are printed back without escaping
    # FIX: escape(r['body']) when building the HTML
    items = "".join(f'<div class="box"><b>{r["author"]}</b><br>{r["body"]}</div>' for r in rows)
    return page("Guestbook", f"""<h2>Guestbook</h2>
<form method="post"><textarea name="body" rows="3" placeholder="Write a comment"></textarea>
<button>Post</button></form>{items}""")


# ---------- 4. Profile: IDOR (broken access control) ----------
@app.route("/profile")
def profile():
    uid = request.args.get("id", "2")
    # VULN: any id can be viewed, even when it is not your account
    # FIX: if session.get("id") != int(uid): return "Forbidden", 403
    row = db().execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not row:
        return page("Profile", "<p>No such account.</p>")
    return page("Profile", f"""<h2>Account: {row['username']}</h2>
<div class="box">Role: {row['role']}<br>Balance: {row['balance']} ETB (fake)<br>
Note: {row['note']}</div>""")


# ---------- 5. Upload: unrestricted file upload ----------
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "static", "uploads")


@app.route("/upload", methods=["GET", "POST"])
def upload():
    msg = ""
    if request.method == "POST":
        f = request.files.get("file")
        if f and f.filename:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            # VULN: no check of file type, size, or name (any file, e.g. .html, is accepted)
            # FIX: allow only images, and never trust the user's filename:
            #   from werkzeug.utils import secure_filename
            #   import uuid
            #   ext = os.path.splitext(f.filename)[1].lower()
            #   if ext not in (".jpg", ".jpeg", ".png"): return "Not allowed", 400
            #   name = uuid.uuid4().hex + ext
            name = f.filename
            f.save(os.path.join(UPLOAD_DIR, name))
            msg = f'<div class="box">Saved: <a href="/static/uploads/{name}">{name}</a></div>'
    return page("Upload", f"""<h2>Upload your profile photo</h2>{msg}
<form method="post" enctype="multipart/form-data"><input type="file" name="file">
<button>Upload</button></form>""")


# ---------- 6. Download: path traversal ----------
FILES_DIR = os.path.join(os.path.dirname(__file__), "files")


@app.route("/download")
def download():
    name = request.args.get("file", "welcome.txt")
    # VULN: the file name is joined to the folder without checking for ../
    path = os.path.join(FILES_DIR, name)
    # FIX: keep only the base name and confirm it stays inside FILES_DIR:
    #   from werkzeug.utils import safe_join
    #   path = safe_join(FILES_DIR, name)
    #   if path is None: return "Forbidden", 403
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            content = fh.read()
    except Exception as e:
        return page("Files", f'<div class="err">Error: {e}</div>')
    return page("Files", f"<h2>{name}</h2><pre class='box'>{content}</pre>")


# ---------- About: your name and photo ----------
@app.route("/about")
def about():
    return page("About", """<h2>About</h2>
<img class="me" src="/static/getachew.jpg" alt="Getachew"
 onerror="this.style.display='none'">
<p><b>Developed by Getachew</b></p>
<p>I built this site to practice finding and fixing web security weaknesses.</p>""")


if __name__ == "__main__":
    init_db()
    # 127.0.0.1 = only your own computer can reach it. Do NOT change to 0.0.0.0.
    app.run(host="127.0.0.1", port=5000, debug=False)
