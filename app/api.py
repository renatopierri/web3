from flask import Blueprint, jsonify, session

from .extensions import db
from .models import Usuario
from .session_guard import login_required, remaining_seconds, session_is_valid

bp = Blueprint("api", __name__, url_prefix="/api")


@bp.get("/session")
def session_status():
    if not session_is_valid(touch=False):
        return jsonify(authenticated=False)
    return jsonify(authenticated=True, remaining_seconds=remaining_seconds())


@bp.get("/profile")
@login_required(api=True)
def profile():
    usuario = db.session.get(Usuario, session["google_id"])
    if usuario is None:
        session.clear()
        return jsonify(error="unauthorized"), 401
    return jsonify(nome=usuario.nome, email=usuario.email, database_accessed=True)
