"""ItemService 비즈니스 로직 테스트.

SQLite in-memory DB를 사용하여 ItemService의
CRUD 및 에러 케이스를 검증합니다.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from src.core.exceptions import NotFoundException
from src.schemas.item import ItemCreate, ItemUpdate
from src.services.item import ItemService


def make_service(session: AsyncSession) -> ItemService:
    """테스트용 서비스 생성. reader/writer 모두 같은 세션 사용."""
    return ItemService(writer_session=session, reader_session=session)


# --- Create ---


@pytest.mark.asyncio
async def test_create_item(session: AsyncSession):
    """Item 생성 후 필드 확인."""
    service = make_service(session)
    item = await service.create_item(ItemCreate(name="new-item", description="hello"))
    assert item.id is not None
    assert item.name == "new-item"
    assert item.description == "hello"


@pytest.mark.asyncio
async def test_create_item_without_description(session: AsyncSession):
    """description 없이 생성."""
    service = make_service(session)
    item = await service.create_item(ItemCreate(name="minimal"))
    assert item.description is None


# --- Get ---


@pytest.mark.asyncio
async def test_get_item(session: AsyncSession):
    """존재하는 Item 조회."""
    service = make_service(session)
    created = await service.create_item(ItemCreate(name="find-me"))
    found = await service.get_item(created.id)
    assert found.id == created.id
    assert found.name == "find-me"


@pytest.mark.asyncio
async def test_get_item_not_found(session: AsyncSession):
    """존재하지 않는 Item 조회 시 NotFoundException 발생."""
    service = make_service(session)
    with pytest.raises(NotFoundException) as exc_info:
        await service.get_item(9999)
    assert "9999" in exc_info.value.message


# --- Get Items (페이지네이션) ---


@pytest.mark.asyncio
async def test_get_items_pagination(session: AsyncSession):
    """다건 조회 시 items, total 반환 확인."""
    service = make_service(session)
    for i in range(5):
        await service.create_item(ItemCreate(name=f"item-{i}"))

    items, total = await service.get_items(offset=0, limit=3)
    assert len(items) == 3
    assert total == 5


@pytest.mark.asyncio
async def test_get_items_empty(session: AsyncSession):
    """데이터 없을 때 빈 리스트 + total 0."""
    service = make_service(session)
    items, total = await service.get_items()
    assert items == []
    assert total == 0


# --- Update ---


@pytest.mark.asyncio
async def test_update_item(session: AsyncSession):
    """Item 전체 필드 업데이트."""
    service = make_service(session)
    created = await service.create_item(ItemCreate(name="old-name", description="old-desc"))

    updated = await service.update_item(
        created.id,
        ItemUpdate(name="new-name", description="new-desc"),
    )
    assert updated.name == "new-name"
    assert updated.description == "new-desc"


@pytest.mark.asyncio
async def test_update_item_partial(session: AsyncSession):
    """일부 필드만 업데이트 시 나머지 유지."""
    service = make_service(session)
    created = await service.create_item(ItemCreate(name="keep", description="change"))

    updated = await service.update_item(created.id, ItemUpdate(description="changed"))
    assert updated.name == "keep"
    assert updated.description == "changed"


@pytest.mark.asyncio
async def test_update_item_not_found(session: AsyncSession):
    """존재하지 않는 Item 업데이트 시 NotFoundException."""
    service = make_service(session)
    with pytest.raises(NotFoundException):
        await service.update_item(9999, ItemUpdate(name="nope"))


# --- Delete ---


@pytest.mark.asyncio
async def test_delete_item(session: AsyncSession):
    """Item 삭제 후 조회 시 NotFoundException."""
    service = make_service(session)
    created = await service.create_item(ItemCreate(name="delete-me"))

    await service.delete_item(created.id)
    with pytest.raises(NotFoundException):
        await service.get_item(created.id)


@pytest.mark.asyncio
async def test_delete_item_not_found(session: AsyncSession):
    """존재하지 않는 Item 삭제 시 NotFoundException."""
    service = make_service(session)
    with pytest.raises(NotFoundException):
        await service.delete_item(9999)
