def test_register_success(client, unique_email):
    response = client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "email": unique_email, "password": "SecurePass123",
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == unique_email
    assert data["is_email_verified"] is False


def test_register_duplicate_email_fails(client, unique_email):
    payload = {"full_name": "Test User", "email": unique_email, "password": "SecurePass123"}
    client.post("/api/v1/auth/register", json=payload)
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 409


def test_login_success(client, unique_email):
    client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "email": unique_email, "password": "SecurePass123",
    })
    response = client.post("/api/v1/auth/login", json={"email": unique_email, "password": "SecurePass123"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_login_wrong_password_fails(client, unique_email):
    client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "email": unique_email, "password": "SecurePass123",
    })
    response = client.post("/api/v1/auth/login", json={"email": unique_email, "password": "WrongPassword"})
    assert response.status_code == 401


def test_get_me_requires_auth(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_get_me_with_valid_token(client, unique_email):
    client.post("/api/v1/auth/register", json={
        "full_name": "Test User", "email": unique_email, "password": "SecurePass123",
    })
    login = client.post("/api/v1/auth/login", json={"email": unique_email, "password": "SecurePass123"})
    token = login.json()["access_token"]
    response = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == unique_email
