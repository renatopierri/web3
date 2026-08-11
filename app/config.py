import os
from pathlib import Path

from cachelib.file import FileSystemCache


def codespaces_base_url() -> str | None:
    name = os.getenv("CODESPACE_NAME")
    domain = os.getenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN")
    if name and domain:
        return f"https://{name}-3000.{domain}"
    return None


def build_config(instance_path: str) -> dict:
    instance = Path(instance_path)
    session_dir = instance / "sessions"
    session_dir.mkdir(parents=True, exist_ok=True)
    base_url = os.getenv("APP_BASE_URL") or codespaces_base_url()
    return {
        "SECRET_KEY": os.getenv("FLASK_SECRET_KEY"),
        "GOOGLE_CLIENT_ID": os.getenv("GOOGLE_CLIENT_ID"),
        "GOOGLE_CLIENT_SECRET": os.getenv("GOOGLE_CLIENT_SECRET"),
        "APP_BASE_URL": base_url.rstrip("/") if base_url else None,
        "SQLALCHEMY_DATABASE_URI": os.getenv(
            "DATABASE_URL", f"sqlite:///{(instance / 'app.sqlite').as_posix()}"
        ),
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
        "SESSION_TYPE": "cachelib",
        "SESSION_CACHELIB": FileSystemCache(str(session_dir), threshold=500),
        "SESSION_PERMANENT": False,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": bool(base_url and base_url.startswith("https://")),
    }
