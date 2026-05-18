"""Item API endpoints."""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from src.api.deps import get_db, require_auth, get_current_user_id
from src.schemas.item import ItemCreate, ItemUpdate, ItemResponse, ItemList
from src.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])

@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(require_auth)
) -> ItemResponse:
    """Create new item."""
    item = ItemService.create(db, item_data, owner_id=user_id)
    return ItemResponse(**item.to_dict())

@router.get("/", response_model=ItemList)
def list_items(
    status: Optional[str] = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
    user_id: Optional[str] = Depends(get_current_user_id)
) -> ItemList:
    """List items with pagination."""
    items, total = ItemService.list_items(db, owner_id=user_id, status=status, page=page, page_size=page_size)
    return ItemList(
        items=[ItemResponse(**item.to_dict()) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        has_next=page * page_size < total,
        has_prev=page > 1
    )

@router.get("/" + "{item_id}", response_model=ItemResponse)
def get_item(
    item_id: str,
    db: Session = Depends(get_db),
    user_id: Optional[str] = Depends(get_current_user_id)
) -> ItemResponse:
    """Get item by ID."""
    item = ItemService.get_by_id(db, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemResponse(**item.to_dict())

@router.put("/" + "{item_id}", response_model=ItemResponse)
def update_item(
    item_id: str,
    item_update: ItemUpdate,
    db: Session = Depends(get_db),
    user_id: str = Depends(require_auth)
) -> ItemResponse:
    """Update item."""
    item = ItemService.update(db, item_id, item_update)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return ItemResponse(**item.to_dict())

@router.delete("/" + "{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(require_auth)
) -> None:
    """Delete item."""
    if not ItemService.delete(db, item_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
