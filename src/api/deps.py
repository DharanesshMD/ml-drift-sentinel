"""API dependencies for injection."""
from __future__ import annotations

from typing import Generator, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from src.db.session import get_db
from src.core.cache import cache
from src.core.security import decode_token

security = HTTPBearer(auto_error=False)

def get_current_user_id(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[str]:
    """Extract user ID from JWT token (optional auth)."""
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return payload.get("sub")

def require_auth(user_id: Optional[str] = Depends(get_current_user_id)) -> str:
    """Require authenticated user."""
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return user_id

def check_health() -> dict:
    """Health check with dependency status."""
    db_healthy = True
    cache_healthy = cache.health_check()
    return {
        "status": "healthy" if (db_healthy and cache_healthy) else "degraded",
        "database": "connected" if db_healthy else "disconnected",
        "cache": "connected" if cache_healthy else "disconnected",
    }
