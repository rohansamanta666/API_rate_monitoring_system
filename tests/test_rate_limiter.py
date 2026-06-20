import pytest
import fakeredis
import time
from app.services.rate_limiter import RateLimiter

@pytest.fixture
def fake_redis_client():
    return fakeredis.FakeRedis(decode_responses=True)

@pytest.fixture
def rate_limiter(fake_redis_client):
    return RateLimiter(client=fake_redis_client)

def test_rate_limiter_allows_initial_burst(rate_limiter):
    # Burst capacity 5, limit 10 per 60s
    identifier = "user_123"
    for _ in range(5):
        assert rate_limiter.is_allowed(identifier, limit=10, window_seconds=60, burst_capacity=5) is True

def test_rate_limiter_blocks_after_burst(rate_limiter):
    identifier = "user_456"
    for _ in range(3):
        assert rate_limiter.is_allowed(identifier, limit=10, window_seconds=60, burst_capacity=3) is True
    
    # The 4th request should be blocked because not enough time has passed to refill 1 token
    assert rate_limiter.is_allowed(identifier, limit=10, window_seconds=60, burst_capacity=3) is False

def test_rate_limiter_refills_over_time(rate_limiter, monkeypatch):
    identifier = "user_789"
    # limit 1 per second (60 per 60s)
    assert rate_limiter.is_allowed(identifier, limit=60, window_seconds=60, burst_capacity=1) is True
    assert rate_limiter.is_allowed(identifier, limit=60, window_seconds=60, burst_capacity=1) is False
    
    # Fast forward time by 1.1 seconds
    original_time = time.time
    monkeypatch.setattr(time, 'time', lambda: original_time() + 1.1)
    
    # Now it should be allowed again
    assert rate_limiter.is_allowed(identifier, limit=60, window_seconds=60, burst_capacity=1) is True
