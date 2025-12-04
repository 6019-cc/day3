import sqlite3
from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"]) 
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            FOREIGN KEY(role_id) REFERENCES roles(id)
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
        """
    )
    db.execute("INSERT OR IGNORE INTO roles(name) VALUES(?)", ("admin",))
    db.execute("INSERT OR IGNORE INTO roles(name) VALUES(?)", ("user",))
    admin_role_id = db.execute("SELECT id FROM roles WHERE name=?", ("admin",)).fetchone()[0]
    db.execute(
        "INSERT OR IGNORE INTO users(username, password_hash, role_id) VALUES(?,?,?)",
        ("admin", generate_password_hash("admin123"), admin_role_id),
    )
    db.execute(
        "INSERT OR IGNORE INTO settings(key, value) VALUES(?, ?)",
        ("app_name", "政企智能舆情分析报告生成智能体应用系统"),
    )
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)


def get_setting(key, default=None):
    db = get_db()
    row = db.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row[0] if row else default
