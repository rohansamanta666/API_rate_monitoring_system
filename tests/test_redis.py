import pytest
import fakeredis
from app.core.redis import RedisService

@pytest.fixture
def redis_service():
    # Use fakeredis for testing without a real Redis server
    fake_client = fakeredis.FakeRedis(decode_responses=True)
    return RedisService(client=fake_client)

def test_set_and_get_value(redis_service):
    redis_service.set_value("test_key", "test_value")
    assert redis_service.get_value("test_key") == "test_value"

def test_delete_value(redis_service):
    redis_service.set_value("test_key", "test_value")
    redis_service.delete_value("test_key")
    assert redis_service.get_value("test_key") is None

def test_increment(redis_service):
    redis_service.set_value("counter", "10")
    new_val = redis_service.increment("counter", 5)
    assert new_val == 15
    assert redis_service.get_value("counter") == "15"

def test_set_value_with_expire(redis_service):
    redis_service.set_value("expire_key", "value", expire=1)
    assert redis_service.get_value("expire_key") == "value"
    # Fakeredis handles TTL, but simulating time passing requires time.sleep or fakeredis specifics.
    # For a basic test, we just ensure it doesn't crash.
