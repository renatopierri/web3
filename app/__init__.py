import os

from dotenv import load_dotenv
from flask import Flask

from .config import build_config
from .extensions import db, oauth, server_session


def create_app(test_config: dict | None = None) -> Flask:
    load_dotenv()
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_mapping(build_config(app.instance_path))
    if test_config:
        app.config.update(test_config)

    if not app.testing:
        missing = [
            key
            for key in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "SECRET_KEY")
            if not app.config.get(key)
        ]
        if missing:
            raise RuntimeError("Configuração obrigatória ausente: " + ", ".join(missing))

    db.init_app(app)
    server_session.init_app(app)
    oauth.init_app(app)
    oauth.register(
        name="google",
        client_id=app.config.get("GOOGLE_CLIENT_ID"),
        client_secret=app.config.get("GOOGLE_CLIENT_SECRET"),
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
        overwrite=True,
    )

    from .api import bp as api_bp
    from .auth import bp as auth_bp
    from .pages import bp as pages_bp
    from .session_guard import install_session_guard

    app.register_blueprint(pages_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    install_session_guard(app)
    with app.app_context():
        db.create_all()
    return app
