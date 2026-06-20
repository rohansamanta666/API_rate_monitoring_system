from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import secrets
import hashlib
from app.core.database import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.api_key import APIKey
from app.schemas.api_key import APIKeyCreate, APIKeyResponse, APIKeyCreateResponse

router = APIRouter(prefix="/api-keys", tags=["api_keys"])

def hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()

@router.post("/", response_model=APIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
def create_api_key(api_key_in: APIKeyCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    raw_key = secrets.token_urlsafe(32)
    key_hash = hash_key(raw_key)

    new_api_key = APIKey(
        user_id=current_user.id,
        key_hash=key_hash,
        name=api_key_in.name
    )
    db.add(new_api_key)
    db.commit()
    db.refresh(new_api_key)

    return {
        "id": new_api_key.id,
        "name": new_api_key.name,
        "is_active": new_api_key.is_active,
        "created_at": new_api_key.created_at,
        "raw_key": raw_key
    }

@router.get("/", response_model=List[APIKeyResponse])
def get_api_keys(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(APIKey).filter(APIKey.user_id == current_user.id).all()

@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key(key_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    api_key = db.query(APIKey).filter(APIKey.id == key_id, APIKey.user_id == current_user.id).first()
    if not api_key:
        raise HTTPException(status_code=404, detail="API Key not found")
    
    db.delete(api_key)
    db.commit()
    return None
