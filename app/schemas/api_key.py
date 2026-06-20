from pydantic import BaseModel
from datetime import datetime

class APIKeyCreate(BaseModel):
    name: str

class APIKeyResponse(BaseModel):
    id: int
    name: str
    is_active: bool
    created_at: datetime
    # We do NOT return the key hash, but in a real app we might return the raw key ONCE during creation.
    # For simplicity, we will return the raw key in a separate creation response.

    class Config:
        from_attributes = True

class APIKeyCreateResponse(APIKeyResponse):
    raw_key: str
