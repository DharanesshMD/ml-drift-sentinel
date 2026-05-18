"""Unit tests for service layer."""
from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from src.services.item_service import ItemService
from src.schemas.item import ItemCreate, ItemUpdate
class TestItemService:
    def test_create_item(self, db: Session):
        item_data = ItemCreate(name="Test", description="Test desc", priority=7)
        item = ItemService.create(db, item_data, owner_id="user-123")
        assert item.name == "Test"
        assert item.owner_id == "user-123"
        assert item.id is not None

    def test_get_by_id_returns_none_for_missing(self, db: Session):
        result = ItemService.get_by_id(db, "non-existent-id")
        assert result is None

    def test_list_items_with_pagination(self, db: Session):
        # Create items
        for i in range(10):
            ItemService.create(db, ItemCreate(name=f"Item {i}"), owner_id="user")
        
        items, total = ItemService.list_items(db, page=1, page_size=5)
        assert len(items) == 5
        assert total == 10

    def test_update_item(self, db: Session):
        # Create
        item = ItemService.create(db, ItemCreate(name="Old"), owner_id="user")
        
        # Update
        updated = ItemService.update(db, item.id, ItemUpdate(name="New"))

        assert updated is not None
        assert updated.name == "New"

    def test_delete_item(self, db: Session):
        # Create
        item = ItemService.create(db, ItemCreate(name="To Delete"), owner_id="user")
        
        # Delete
        result = ItemService.delete(db, item.id)
        assert result is True
        
        # Verify
        assert ItemService.get_by_id(db, item.id) is None

    def test_delete_nonexistent_returns_false(self, db: Session):
        result = ItemService.delete(db, "fake-id")
        assert result is False
