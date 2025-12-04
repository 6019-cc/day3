from datetime import datetime
from flask import Blueprint, jsonify, render_template
from .db import get_db
from .collector import collect_baidu_news


bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    db = get_db()
    rows = db.execute("SELECT id, title, created_at FROM notes ORDER BY id DESC").fetchall()
    return render_template("index.html", notes=rows)


@bp.route("/api/notes", methods=["GET"]) 
def api_notes():
    db = get_db()
    rows = db.execute("SELECT id, title, created_at FROM notes ORDER BY id DESC").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.route("/api/notes/demo", methods=["POST"]) 
def api_notes_demo_insert():
    db = get_db()
    db.execute(
        "INSERT INTO notes (title, created_at) VALUES (?, ?)",
        ("Hello Layui + Flask", datetime.utcnow().isoformat()),
    )
    db.commit()
    return jsonify({"ok": True})


@bp.route("/api/collect")
def api_collect():
    from flask import request
    kw = request.args.get("keyword", "")
    items = collect_baidu_news(kw or "泸州")
    mapped = [
        {
            "标题": i["title"],
            "概要": i["summary"],
            "封面": i["cover"],
            "原始URL": i["url"],
            "来源": i["source"],
        }
        for i in items
    ]
    return jsonify(mapped)
