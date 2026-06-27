from flask_jwt_extended import create_access_token

from app.models import User


def test_register_success_normalizes_input(client, app):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "  Alice  ",
            "email": "  ALICE@Example.COM  ",
            "password": "secret123",
        },
    )

    assert response.status_code == 201
    payload = response.get_json()
    assert payload["access_token"]
    assert payload["user"]["username"] == "Alice"
    assert payload["user"]["email"] == "alice@example.com"

    with app.app_context():
        user = User.query.filter_by(username="Alice").first()
        assert user is not None
        assert user.email == "alice@example.com"
        assert user.check_password("secret123")


def test_register_missing_fields_returns_400(client):
    response = client.post("/api/auth/register", json={"username": "name"})

    assert response.status_code == 400
    assert response.get_json()["message"] == "username, email and password are required"


def test_register_duplicate_username_or_email_returns_409(client):
    first = {"username": "tester", "email": "tester@example.com", "password": "pass"}
    second = {"username": "tester", "email": "new@example.com", "password": "pass"}

    assert client.post("/api/auth/register", json=first).status_code == 201
    response = client.post("/api/auth/register", json=second)

    assert response.status_code == 409
    assert response.get_json()["message"] == "User with this username or email already exists"


def test_login_success_and_invalid_credentials(client):
    client.post(
        "/api/auth/register",
        json={"username": "tester", "email": "tester@example.com", "password": "pass"},
    )

    ok = client.post("/api/auth/login", json={"username": "tester", "password": "pass"})
    bad = client.post("/api/auth/login", json={"username": "tester", "password": "wrong"})

    assert ok.status_code == 200
    assert ok.get_json()["user"]["username"] == "tester"
    assert bad.status_code == 401
    assert bad.get_json()["message"] == "Invalid credentials"


def test_me_requires_auth(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_me_returns_user_for_valid_token(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["username"] == "tester"
    assert payload["email"] == "tester@example.com"


def test_me_returns_404_for_missing_user(client, app):
    with app.app_context():
        token = create_access_token(identity="99999")

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 404
    assert response.get_json()["message"] == "User not found"
