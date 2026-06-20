import time
import redis
from app.core.redis import get_redis_client

class RateLimiter:
    def __init__(self, client=None):
        self.client = client or get_redis_client()

    def is_allowed(self, identifier: str, limit: int, window_seconds: int, burst_capacity: int) -> bool:
        """
        Token bucket algorithm using Redis optimistic locking.
        limit: Total tokens to refill over window_seconds.
        burst_capacity: Maximum tokens the bucket can hold.
        """
        key = f"rate_limit:{identifier}"
        refill_rate = limit / window_seconds

        pipe = self.client.pipeline()
        while True:
            try:
                pipe.watch(key)
                data = pipe.hgetall(key)
                now = time.time()
                
                if not data:
                    tokens = float(burst_capacity)
                    last_refill = now
                else:
                    tokens = float(data.get('tokens', burst_capacity))
                    last_refill = float(data.get('last_refill', now))
                
                # Refill tokens based on time elapsed
                elapsed = max(0, now - last_refill)
                tokens = min(burst_capacity, tokens + (elapsed * refill_rate))
                
                if tokens >= 1:
                    tokens -= 1
                    allowed = True
                else:
                    allowed = False
                
                pipe.multi()
                pipe.hset(key, mapping={'tokens': tokens, 'last_refill': now})
                pipe.expire(key, window_seconds * 2)  # Cleanup old keys
                pipe.execute()
                
                return allowed
            
            except redis.WatchError:
                # Concurrent modification, retry
                continue
