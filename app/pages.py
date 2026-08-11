from flask import Blueprint, redirect, render_template, session, url_for

from .extensions import db
from .models import Usuario
from .session_guard import login_required

bp = Blueprint("pages", __name__)


@bp.get("/")
def login():
    return render_template("login.html")


@bp.get("/app")
@login_required()
def app_page():
    usuario = db.session.get(Usuario, session["google_id"])
    if usuario is None:
        session.clear()
        return redirect(url_for("pages.login"))
    return render_template("app.html", usuario=usuario)

