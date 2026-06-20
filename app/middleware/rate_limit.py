import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.database import SessionLocal
from app.services.rate_limiter import RateLimiter
from app.models.log import RequestLog
from app.models.api_key import APIKey
from app.core.security import decode_access_token
import os

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.rate_limiter = RateLimiter()
        self.default_rpm = int(os.getenv("DEFAULT_RPM_LIMIT", "60"))
        self.default_burst = int(os.getenv("DEFAULT_BURST_CAPACITY", "10"))

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Determine client identity (API Key or JWT)
        auth_header = request.headers.get("Authorization")
        api_key_header = request.headers.get("X-API-Key")
        
        identifier = "anonymous"
        user_id = None
        api_key_id = None
        
        db = SessionLocal()
        try:
            if api_key_header:
                import hashlib
                key_hash = hashlib.sha256(api_key_header.encode()).hexdigest()
                api_key_record = db.query(APIKey).filter(APIKey.key_hash == key_hash).first()
                if api_key_record:
                    identifier = f"api_key:{api_key_record.id}"
                    user_id = api_key_record.user_id
                    api_key_id = api_key_record.id
                else:
                    identifier = "invalid_api_key"
            elif auth_header and auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                payload = decode_access_token(token)
                if payload and payload.get("sub"):
                    user_id = int(payload.get("sub"))
                    identifier = f"user:{user_id}"
            
            endpoint = request.url.path
            
            # Rate Limiting Logic
            was_blocked = False
            response_code = 200
            
            if identifier != "anonymous" and identifier != "invalid_api_key":
                is_allowed = self.rate_limiter.is_allowed(
                    identifier=identifier,
                    limit=self.default_rpm,
                    window_seconds=60,
                    burst_capacity=self.default_burst
                )
                if not is_allowed:
                    was_blocked = True
                    response_code = 429
            
            if was_blocked:
                response = JSONResponse({"detail": "Rate limit exceeded"}, status_code=429)
            else:
                response = await call_next(request)
                response_code = response.status_code
            
            # Log the request
            latency_ms = (time.time() - start_time) * 1000
            
            log_entry = RequestLog(
                user_id=user_id,
                api_key_id=api_key_id,
                endpoint=endpoint,
                response_code=response_code,
                latency_ms=latency_ms,
                was_blocked=was_blocked
            )
            db.add(log_entry)
            db.commit()
            
            return response
            
        finally:
            db.close()
