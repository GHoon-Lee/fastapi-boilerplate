from fastapi import APIRouter

from src.views.v1.item import router as item_router

# v1 API 라우터 집합 — 새 도메인 라우터는 여기에 include
v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(item_router, prefix="/items", tags=["items"])
