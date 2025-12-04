import os
from flask import Flask


def create_app():
    app = Flask(
        __name__,
        static_folder="../static",
        template_folder="../templates",
    )

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")
    app.config.setdefault(
        "DATABASE", os.path.join(os.path.dirname(__file__), "app.sqlite")
    )

    from .db import init_app as _init_db_app, init_db, get_setting
    _init_db_app(app)

    with app.app_context():
        init_db()

    @app.context_processor
    def inject_settings():
        return {"app_name": get_setting("app_name", "应用系统")}

    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix="/auth")

    from .admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app

