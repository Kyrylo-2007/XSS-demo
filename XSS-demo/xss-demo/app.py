from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3
import os

app = Flask(__name__)

DATABASE = "database.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL
        )
    """)
    db.commit()


@app.before_request
def setup_database():
    init_db()


@app.after_request
def add_security_headers(response):
    # CSP for the safe version
    #response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'"
    return response


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/comments", methods=["GET", "POST"])
def comments():
    db = get_db()

    if request.method == "POST":
        content = request.form.get("content", "")
        db.execute("INSERT INTO comments (content) VALUES (?)", (content,))
        db.commit()
        return redirect(url_for("comments"))

    rows = db.execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
    return render_template("comments.html", comments=rows)


@app.route("/comments-safe", methods=["GET", "POST"])
def comments_safe():
    db = get_db()

    if request.method == "POST":
        content = request.form.get("content", "")
        db.execute("INSERT INTO comments (content) VALUES (?)", (content,))
        db.commit()
        return redirect(url_for("comments_safe"))

    rows = db.execute("SELECT * FROM comments ORDER BY id DESC").fetchall()
    return render_template("comments_safe.html", comments=rows)


@app.route("/clear")
def clear_comments():
    db = get_db()
    db.execute("DELETE FROM comments")
    db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)