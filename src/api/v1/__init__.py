"""API v1 router."""
from fastapi import APIRouter

from src.api.v1.items import router as items_router

router = APIRouter(prefix="/api/v1")
router.include_router(items_router)
