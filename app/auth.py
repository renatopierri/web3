import logging

from flask import Blueprint, current_app, flash, redirect, session, url_for

from . import time
from .extensions import db, oauth
from .models import Acesso, Usuario

bp = Blueprint("auth", __name__, url_prefix="/auth")
logger = logging.getLogger(__name__)


def callback_url() -> str:
    base_url = current_app.config.get("APP_BASE_URL")
    return f"{base_url}/auth/callback" if base_url else url_for("auth.callback", _external=True)


@bp.get("/google")
def google_login():
    return oauth.google.authorize_redirect(callback_url())


@bp.get("/callback")
def callback():
    try:
        token = oauth.google.authorize_access_token()
        identity = token.get("userinfo") or oauth.google.parse_id_token(token)
        google_id = identity.get("sub")
        nome = identity.get("name")
        email = identity.get("email")
        if not all((google_id, nome, email)):
            raise ValueError("Claims obrigatórios ausentes no ID token")

        now = time.utcnow()
        usuario = db.session.get(Usuario, google_id)
        if usuario is None:
            usuario = Usuario(
                google_id=google_id, nome=nome, email=email, primeiro_acesso=now
            )
            db.session.add(usuario)
        else:
            usuario.nome = nome
            usuario.email = email
        db.session.add(Acesso(google_id=google_id, nome=nome, acessado_em=now))
        db.session.commit()

        session.clear()
        session["google_id"] = google_id
        session["last_activity"] = now.isoformat()
        return redirect(url_for("pages.app_page"))
    except Exception:
        db.session.rollback()
        session.clear()
        logger.exception("Falha no fluxo de autenticação Google")
        flash("Não foi possível realizar o login com o Google.", "error")
        return redirect(url_for("pages.login"))


@bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("pages.login"))
