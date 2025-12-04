from flask import Blueprint, render_template, request, redirect, url_for, session
from .db import get_db
from .utils import login_required, admin_required


bp = Blueprint("admin", __name__)


@bp.route("/")
@login_required
def dashboard():
    return render_template("admin/dashboard.html")


@bp.route("/users", methods=["GET", "POST"]) 
@login_required
@admin_required
def users():
    db = get_db()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "user")
        role_id = db.execute("SELECT id FROM roles WHERE name=?", (role,)).fetchone()[0]
        from werkzeug.security import generate_password_hash
        db.execute(
            "INSERT INTO users(username, password_hash, role_id) VALUES(?,?,?)",
            (username, generate_password_hash(password), role_id),
        )
        db.commit()
        return redirect(url_for("admin.users"))
    rows = db.execute(
        "SELECT u.id, u.username, r.name as role FROM users u JOIN roles r ON u.role_id=r.id ORDER BY u.id DESC"
    ).fetchall()
    roles = db.execute("SELECT name FROM roles").fetchall()
    return render_template("admin/users.html", users=rows, roles=[r[0] for r in roles])


@bp.route("/roles", methods=["GET", "POST"]) 
@login_required
@admin_required
def roles():
    db = get_db()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            db.execute("INSERT OR IGNORE INTO roles(name) VALUES(?)", (name,))
            db.commit()
        return redirect(url_for("admin.roles"))
    rows = db.execute("SELECT id, name FROM roles ORDER BY id DESC").fetchall()
    return render_template("admin/roles.html", roles=rows)


@bp.route("/settings", methods=["GET", "POST"]) 
@login_required
@admin_required
def settings():
    db = get_db()
    if request.method == "POST":
        app_name = request.form.get("app_name", "").strip()
        logo = request.form.get("logo", "").strip()
        db.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", ("app_name", app_name))
        db.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", ("logo", logo))
        db.commit()
        return redirect(url_for("admin.settings"))
    s_rows = db.execute("SELECT key, value FROM settings").fetchall()
    data = {r[0]: r[1] for r in s_rows}
    return render_template("admin/settings.html", data=data)


@bp.route("/reports")
@login_required
def reports():
    return render_template("admin/reports.html")
