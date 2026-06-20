from tests.conftest import client
import pytest
from unittest.mock import patch
import fakeredis
import app.services.rate_limiter

@pytest.fixture(autouse=True)
def mock_redis():
    fake_client = fakeredis.FakeRedis(decode_responses=True)
    with patch('app.services.rate_limiter.get_redis_client', return_value=fake_client):
        yield fake_client

def get_auth_token():
    client.post("/auth/register", json={"email": "middleware@example.com", "password": "password123"})
    response = client.post("/auth/login", json={"email": "middleware@example.com", "password": "password123"})
    return response.json()["access_token"]

def test_middleware_allows_request():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/", headers=headers)
    assert response.status_code == 200

@patch('app.services.rate_limiter.RateLimiter.is_allowed', return_value=False)
def test_middleware_blocks_request(mock_is_allowed):
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/", headers=headers)
    assert response.status_code == 429
    assert response.json()["detail"] == "Rate limit exceeded"
