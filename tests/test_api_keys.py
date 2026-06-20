from tests.conftest import client

def get_auth_token():
    client.post("/auth/register", json={"email": "api_user@example.com", "password": "password123"})
    response = client.post("/auth/login", json={"email": "api_user@example.com", "password": "password123"})
    return response.json()["access_token"]

def test_create_api_key():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}
    response = client.post("/api-keys/", json={"name": "Test Key"}, headers=headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Key"
    assert "raw_key" in data

def test_get_api_keys():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}
    client.post("/api-keys/", json={"name": "Test Key 1"}, headers=headers)
    client.post("/api-keys/", json={"name": "Test Key 2"}, headers=headers)
    
    response = client.get("/api-keys/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 2
    assert "raw_key" not in data[0]

def test_revoke_api_key():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}
    create_resp = client.post("/api-keys/", json={"name": "Test Key Revoke"}, headers=headers)
    key_id = create_resp.json()["id"]
    
    del_resp = client.delete(f"/api-keys/{key_id}", headers=headers)
    assert del_resp.status_code == 204
    
    get_resp = client.get("/api-keys/", headers=headers)
    keys = get_resp.json()
    assert not any(k["id"] == key_id for k in keys)
