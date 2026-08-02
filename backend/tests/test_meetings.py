def _auth_headers(client, email):
    client.post("/api/v1/auth/register", json={"full_name": "Test User", "email": email, "password": "SecurePass123"})
    login = client.post("/api/v1/auth/login", json={"email": email, "password": "SecurePass123"})
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_meeting_record(client, unique_email):
    headers = _auth_headers(client, unique_email)
    response = client.post("/api/v1/meetings", json={
        "title": "Sprint Planning", "meeting_date": "2026-08-01T10:00:00Z",
        "notes": "Planning for next sprint", "tags": ["sprint", "planning"], "participant_names": ["Alice", "Bob"],
    }, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Sprint Planning"
    assert len(data["participants"]) == 2


def test_list_meetings_empty(client, unique_email):
    headers = _auth_headers(client, unique_email)
    response = client.get("/api/v1/meetings", headers=headers)
    assert response.status_code == 200
    assert response.json() == []


def test_get_nonexistent_meeting_404(client, unique_email):
    headers = _auth_headers(client, unique_email)
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/api/v1/meetings/{fake_id}", headers=headers)
    assert response.status_code == 404


def test_meetings_require_auth(client):
    response = client.get("/api/v1/meetings")
    assert response.status_code == 401
