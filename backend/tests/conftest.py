import pytest

from app import create_app
from app.config import Config
from app.extensions import db


@pytest.fixture()
def app(tmp_path):
    db_path = tmp_path / "test.db"
    Config.SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"
    Config.LASTFM_API_KEY = "test-lastfm-key"
    Config.SETLISTFM_API_KEY = "test-setlist-key"

    application = create_app()
    application.config.update(TESTING=True)

    with application.app_context():
        db.drop_all()
        db.create_all()

    yield application

    with application.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_headers(client):
    register_response = client.post(
        "/api/auth/register",
        json={
            "username": "tester",
            "email": "tester@example.com",
            "password": "strong-password",
        },
    )
    token = register_response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
