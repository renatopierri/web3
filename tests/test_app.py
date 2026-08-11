from datetime import datetime, timedelta, timezone

from flask import redirect

from app import time
from app.extensions import db, oauth
from app.models import Acesso, Usuario


IDENTITY = {"sub": "google-123", "name": "Ada Lovelace", "email": "ada@example.com"}


def mock_google(monkeypatch, identity=None):
    monkeypatch.setattr(
        oauth.google,
        "authorize_access_token",
        lambda: {"userinfo": identity or IDENTITY},
    )


def login(client, monkeypatch, identity=None):
    mock_google(monkeypatch, identity)
    return client.get("/auth/callback")


def test_home_shows_logged_out(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Deslogado" in response.text


def test_app_redirects_when_logged_out(client):
    response = client.get("/app")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_profile_is_unauthorized_when_logged_out(client):
    response = client.get("/api/profile")
    assert response.status_code == 401
    assert response.get_json() == {"error": "unauthorized"}


def test_login_start_redirects_to_provider(client, monkeypatch):
    monkeypatch.setattr(
        oauth.google,
        "authorize_redirect",
        lambda redirect_uri: redirect("https://accounts.example/authorize"),
    )
    response = client.get("/auth/google")
    assert response.status_code == 302
    assert response.headers["Location"] == "https://accounts.example/authorize"


def test_callback_creates_user_and_access(app, client, monkeypatch):
    response = login(client, monkeypatch)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/app")
    with app.app_context():
        assert db.session.get(Usuario, "google-123").email == "ada@example.com"
        assert db.session.scalar(db.select(db.func.count(Acesso.id))) == 1


def test_second_login_updates_user_without_duplication(app, client, monkeypatch):
    login(client, monkeypatch)
    changed = {"sub": "google-123", "name": "Ada Byron", "email": "byron@example.com"}
    login(client, monkeypatch, changed)
    with app.app_context():
        assert db.session.scalar(db.select(db.func.count(Usuario.google_id))) == 1
        assert db.session.scalar(db.select(db.func.count(Acesso.id))) == 2
        user = db.session.get(Usuario, "google-123")
        assert (user.nome, user.email) == ("Ada Byron", "byron@example.com")


def test_app_and_profile_show_database_user(client, monkeypatch):
    login(client, monkeypatch)
    page = client.get("/app")
    assert all(value in page.text for value in ("Logado", "Ada Lovelace", "ada@example.com"))
    profile = client.get("/api/profile")
    assert profile.status_code == 200
    assert profile.get_json() == {
        "nome": "Ada Lovelace",
        "email": "ada@example.com",
        "database_accessed": True,
    }


def test_logout_clears_session(client, monkeypatch):
    login(client, monkeypatch)
    assert client.post("/auth/logout").status_code == 302
    assert client.get("/api/profile").status_code == 401


def test_session_expires_after_five_minutes(client, monkeypatch):
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(time, "utcnow", lambda: now)
    login(client, monkeypatch)
    monkeypatch.setattr(time, "utcnow", lambda: now + timedelta(minutes=5))
    response = client.get("/api/profile")
    assert response.status_code == 401
    assert client.get("/api/session").get_json() == {"authenticated": False}


def test_valid_activity_renews_last_activity(client, monkeypatch):
    now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(time, "utcnow", lambda: now)
    login(client, monkeypatch)
    later = now + timedelta(minutes=4)
    monkeypatch.setattr(time, "utcnow", lambda: later)
    assert client.get("/api/profile").status_code == 200
    with client.session_transaction() as stored:
        assert datetime.fromisoformat(stored["last_activity"]) == later


def test_callback_failure_shows_safe_message(client, monkeypatch):
    monkeypatch.setattr(oauth.google, "authorize_access_token", lambda: (_ for _ in ()).throw(RuntimeError("failure")))
    response = client.get("/auth/callback", follow_redirects=True)
    assert "Não foi possível realizar o login com o Google." in response.text
