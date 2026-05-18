"""Redis cache layer with connection pooling and serialization."""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

import redis

from src.config import settings

logger = logging.getLogger(__name__)

class CacheClient:
    """Redis cache client with JSON serialization."""
    
    def __init__(self) -> None:
        self._client: Optional[redis.Redis] = None
    
    def connect(self) -> redis.Redis:
        """Get or create Redis connection."""
        if self._client is None:
            self._client = redis.from_url(
                settings.redis_url,
                max_connections=settings.redis_pool_size,
                decode_responses=True
            )
        return self._client
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        try:
            client = self.connect()
            data = client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.warning(f"Cache get error: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in cache with optional TTL."""
        try:
            client = self.connect()
            ttl = ttl or settings.cache_ttl_seconds
            return client.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.warning(f"Cache set error: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            client = self.connect()
            return bool(client.delete(key))
        except Exception as e:
            logger.warning(f"Cache delete error: {e}")
            return False
    
    def health_check(self) -> bool:
        """Check Redis connectivity."""
        try:
            client = self.connect()
            return client.ping()
        except Exception:
            return False

cache = CacheClient()
