from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.dependencies import get_reader_session, get_writer_session
from src.schemas.base import BaseResponse, PaginatedResponse, PaginationParams
from src.schemas.item import ItemCreate, ItemResponse, ItemUpdate
from src.services.item import ItemService

router = APIRouter()


def get_item_service(
    writer_session: AsyncSession = Depends(get_writer_session),
    reader_session: AsyncSession = Depends(get_reader_session),
) -> ItemService:
    """쓰기 + 읽기 세션을 모두 주입하는 ItemService. (CUD 엔드포인트용)"""
    return ItemService(writer_session=writer_session, reader_session=reader_session)


def get_item_reader_service(
    reader_session: AsyncSession = Depends(get_reader_session),
) -> ItemService:
    """읽기 세션만 주입하는 ItemService. (읽기 전용 엔드포인트용)"""
    return ItemService(writer_session=reader_session, reader_session=reader_session)


@router.get("", response_model=PaginatedResponse[ItemResponse])
async def list_items(
    pagination: PaginationParams = Depends(),
    service: ItemService = Depends(get_item_reader_service),
):
    """Item 목록 조회 (페이지네이션)."""
    items, total = await service.get_items(offset=pagination.offset, limit=pagination.size)
    return PaginatedResponse(
        data=[ItemResponse.model_validate(item) for item in items],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{item_id}", response_model=BaseResponse[ItemResponse])
async def get_item(
    item_id: int,
    service: ItemService = Depends(get_item_reader_service),
):
    """Item 단건 조회."""
    item = await service.get_item(item_id)
    return BaseResponse(data=ItemResponse.model_validate(item))


@router.post("", response_model=BaseResponse[ItemResponse], status_code=201)
async def create_item(
    body: ItemCreate,
    service: ItemService = Depends(get_item_service),
):
    """Item 생성."""
    item = await service.create_item(body)
    return BaseResponse(data=ItemResponse.model_validate(item))


@router.patch("/{item_id}", response_model=BaseResponse[ItemResponse])
async def update_item(
    item_id: int,
    body: ItemUpdate,
    service: ItemService = Depends(get_item_service),
):
    """Item 수정."""
    item = await service.update_item(item_id, body)
    return BaseResponse(data=ItemResponse.model_validate(item))


@router.delete("/{item_id}", status_code=204)
async def delete_item(
    item_id: int,
    service: ItemService = Depends(get_item_service),
):
    """Item 삭제."""
    await service.delete_item(item_id)
