"""Item request/response schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field, validator

class ItemBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    priority: int = Field(default=5, ge=1, le=10)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator("priority")
    def validate_priority(cls, v: int) -> int:
        if not 1 <= v <= 10:
            raise ValueError("Priority must be between 1 and 10")
        return v

class ItemCreate(ItemBase):
    """Schema for creating new items."""
    owner_id: Optional[str] = None

class ItemUpdate(BaseModel):
    """Schema for updating existing items."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    metadata: Optional[Dict[str, Any]] = None

class ItemResponse(ItemBase):
    """Schema for item responses."""
    id: str
    status: str
    created_at: datetime
    updated_at: datetime
    owner_id: Optional[str] = None
    
    class Config:
        orm_mode = True

class ItemList(BaseModel):
    """Schema for paginated item list."""
    items: List[ItemResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
    has_prev: bool
