from flask import Blueprint, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from .db import get_db


bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"]) 
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        row = db.execute(
            "SELECT u.id, u.password_hash, r.name as role FROM users u JOIN roles r ON u.role_id=r.id WHERE username=?",
            (username,),
        ).fetchone()
        if row and check_password_hash(row["password_hash"], password):
            session["user_id"] = row["id"]
            session["role"] = row["role"]
            session["username"] = username
            return redirect(url_for("admin.dashboard"))
        return render_template("auth/login.html", error="用户名或密码错误")
    return render_template("auth/login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
