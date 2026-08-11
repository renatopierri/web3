from pathlib import Path

import pytest

from app import create_app
from app.extensions import db


@pytest.fixture
def app(tmp_path: Path):
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "GOOGLE_CLIENT_ID": "test-client",
            "GOOGLE_CLIENT_SECRET": "test-client-secret",
            "SQLALCHEMY_DATABASE_URI": f"sqlite:///{(tmp_path / 'test.sqlite').as_posix()}",
            "SESSION_COOKIE_SECURE": False,
        }
    )
    yield application
    with application.app_context():
        db.session.remove()
        db.drop_all()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()
