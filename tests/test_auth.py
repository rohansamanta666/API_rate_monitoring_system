from tests.conftest import client

def test_register_user():
    response = client.post("/auth/register", json={"email": "test@example.com", "password": "password123"})
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

def test_register_duplicate_user():
    client.post("/auth/register", json={"email": "test@example.com", "password": "password123"})
    response = client.post("/auth/register", json={"email": "test@example.com", "password": "password123"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

def test_login_user():
    client.post("/auth/register", json={"email": "test2@example.com", "password": "password123"})
    response = client.post("/auth/login", json={"email": "test2@example.com", "password": "password123"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_invalid_password():
    client.post("/auth/register", json={"email": "test3@example.com", "password": "password123"})
    response = client.post("/auth/login", json={"email": "test3@example.com", "password": "wrongpassword"})
    assert response.status_code == 401
