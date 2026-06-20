import os
import redis
from contextlib import contextmanager

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Connection pool for performance
redis_pool = redis.ConnectionPool.from_url(REDIS_URL, decode_responses=True)

def get_redis_client():
    """Returns a Redis client from the connection pool."""
    return redis.Redis(connection_pool=redis_pool)

class RedisService:
    def __init__(self, client=None):
        self.client = client or get_redis_client()

    def set_value(self, key: str, value: str, expire: int = None):
        if expire:
            self.client.setex(key, expire, value)
        else:
            self.client.set(key, value)

    def get_value(self, key: str):
        return self.client.get(key)

    def delete_value(self, key: str):
        self.client.delete(key)

    def increment(self, key: str, amount: int = 1):
        return self.client.incr(key, amount)
