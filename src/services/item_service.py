"""Item business logic with caching and database operations."""
from __future__ import annotations

import logging
from typing import Optional, List, Tuple

from sqlalchemy.orm import Session
from sqlalchemy import desc

from src.models.item import Item
from src.schemas.item import ItemCreate, ItemUpdate
from src.core.cache import cache

logger = logging.getLogger(__name__)

class ItemService:
    """Service for item CRUD operations with caching layer."""
    
    CACHE_PREFIX = "item:"
    CACHE_TTL = 300
    
    @staticmethod
    def _get_cache_key(item_id: str) -> str:
        return f"{ItemService.CACHE_PREFIX}{item_id}"
    
    @classmethod
    def create(cls, db: Session, item_data: ItemCreate, owner_id: Optional[str] = None) -> Item:
        """Create new item with database and cache update."""
        db_item = Item(
            name=item_data.name,
            description=item_data.description,
            priority=item_data.priority,
            metadata=item_data.metadata,
            owner_id=owner_id
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        
        # Cache the new item
        cache.set(cls._get_cache_key(db_item.id), db_item.to_dict(), ttl=cls.CACHE_TTL)
        logger.info(f"Created item {db_item.id}")
        return db_item
    
    @classmethod
    def get_by_id(cls, db: Session, item_id: str) -> Optional[Item]:
        """Get item by ID with cache-aside pattern."""
        cache_key = cls._get_cache_key(item_id)
        
        # Try cache first
        cached = cache.get(cache_key)
        if cached:
            logger.debug(f"Cache hit for item {item_id}")
            # Convert cached dict back to object-like structure
            item = Item()
            for key, value in cached.items():
                setattr(item, key, value)
            return item
        
        # Cache miss - fetch from database
        item = db.query(Item).filter(Item.id == item_id).first()
        if item:
            cache.set(cache_key, item.to_dict(), ttl=cls.CACHE_TTL)
            logger.debug(f"Cached item {item_id}")
        return item
    
    @classmethod
    def list_items(
        cls,
        db: Session,
        owner_id: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Tuple[List[Item], int]:
        """List items with filtering and pagination."""
        query = db.query(Item)
        
        if owner_id:
            query = query.filter(Item.owner_id == owner_id)
        if status:
            query = query.filter(Item.status == status)
        
        total = query.count()
        items = (
            query.order_by(desc(Item.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return items, total
    
    @classmethod
    def update(cls, db: Session, item_id: str, item_update: ItemUpdate) -> Optional[Item]:
        """Update item and invalidate cache."""
        item = db.query(Item).filter(Item.id == item_id).first()
        if not item:
            return None
        
        update_data = item_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)
        
        db.commit()
        db.refresh(item)
        
        # Invalidate and update cache
        cache.set(cls._get_cache_key(item_id), item.to_dict(), ttl=cls.CACHE_TTL)
        logger.info(f"Updated item {item_id}")
        return item
    
    @classmethod
    def delete(cls, db: Session, item_id: str) -> bool:
        """Delete item and invalidate cache."""
        item = db.query(Item).filter(Item.id == item_id).first()
        if not item:
            return False
        
        db.delete(item)
        db.commit()
        
        # Invalidate cache
        cache.delete(cls._get_cache_key(item_id))
        logger.info(f"Deleted item {item_id}")
        return True
