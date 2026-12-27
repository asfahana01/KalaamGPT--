from werkzeug.security import check_password_hash

import app as app_module


def test_registration_login_password_hash_and_logout(authenticated_client):
    client = authenticated_client
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json["user"]["email"] == "test@example.com"

    with app_module.sqlite3.connect(app_module.DB_PATH) as db:
        row = db.execute(
            "SELECT password_hash FROM users WHERE email = ?", ("test@example.com",)
        ).fetchone()
    assert row
    assert row[0] != "Password123"
    assert check_password_hash(row[0], "Password123")

    response = client.post("/api/auth/logout")
    assert response.status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_duplicate_registration(client):
    payload = {
        "full_name": "First User",
        "email": "duplicate@example.com",
        "password": "Password123",
        "confirm_password": "Password123",
    }
    assert client.post("/api/auth/signup", json=payload).status_code == 201
    assert client.post("/api/auth/signup", json=payload).status_code == 409


def test_invalid_login_and_protected_route(client):
    assert client.post("/api/auth/login", json={
        "email": "nobody@example.com",
        "password": "wrong",
    }).status_code == 401
    assert client.get("/api/conversations").status_code == 401


def test_conversation_owned_by_another_user_is_not_accessible(authenticated_client):
    client = authenticated_client
    created = client.post("/api/conversations", json={"title": "Private"})
    conversation_id = created.json["conversation"]["id"]
    client.post("/api/auth/logout")

    client.post("/api/auth/signup", json={
        "full_name": "Other User",
        "email": "other@example.com",
        "password": "Password123",
        "confirm_password": "Password123",
    })
    client.post("/api/auth/login", json={
        "email": "other@example.com",
        "password": "Password123",
    })
    assert client.get(f"/api/conversations/{conversation_id}").status_code == 404
