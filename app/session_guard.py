from datetime import datetime, timezone
from functools import wraps

from flask import Flask, jsonify, redirect, request, session, url_for

from . import time

INACTIVITY_SECONDS = 300


def _as_utc(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def session_is_valid(*, touch: bool = True) -> bool:
    if not session.get("google_id") or not session.get("last_activity"):
        return False
    elapsed = (time.utcnow() - _as_utc(session["last_activity"])).total_seconds()
    if elapsed >= INACTIVITY_SECONDS:
        session.clear()
        return False
    if touch:
        session["last_activity"] = time.utcnow().isoformat()
        session.modified = True
    return True


def install_session_guard(app: Flask) -> None:
    @app.before_request
    def expire_or_refresh_session():
        if not session.get("google_id"):
            return None
        if session_is_valid(touch=True):
            return None
        if request.path.startswith("/api/"):
            return jsonify(error="unauthorized"), 401
        return redirect(url_for("pages.login"))


def login_required(*, api: bool = False):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if session_is_valid(touch=False):
                return view(*args, **kwargs)
            if api:
                return jsonify(error="unauthorized"), 401
            return redirect(url_for("pages.login"))

        return wrapped

    return decorator


def remaining_seconds() -> int:
    if not session.get("last_activity"):
        return 0
    elapsed = (time.utcnow() - _as_utc(session["last_activity"])).total_seconds()
    return max(0, int(INACTIVITY_SECONDS - elapsed))

