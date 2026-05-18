"""Configuration management with environment variable support."""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class Settings:
    """Application settings loaded from environment."""
    # Database
    database_url: str = "postgresql://localhost:5432/service_db"
    database_pool_size: int = 10
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_pool_size: int = 50
    
    # Security
    secret_key: str = "dev-secret-key-change-in-production"
    access_token_expire_minutes: int = 30
    
    # Application
    app_name: str = "ml-drift-sentinel"
    debug: bool = False
    log_level: str = "INFO"
    
    # Cache
    cache_ttl_seconds: int = 300
    
    @classmethod
    def from_env(cls) -> Settings:
        """Load settings from environment variables."""
        return cls(
            database_url=os.getenv("DATABASE_URL", cls.database_url),
            redis_url=os.getenv("REDIS_URL", cls.redis_url),
            secret_key=os.getenv("SECRET_KEY", cls.secret_key),
            debug=os.getenv("DEBUG", "").lower() in ("true", "1", "yes"),
            log_level=os.getenv("LOG_LEVEL", cls.log_level),
        )

settings = Settings.from_env()
