"""BaseRepository CRUD 테스트.

SQLite in-memory DB를 사용하여 BaseRepository의
get, get_multi, count, create, update, delete를 검증합니다.
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from src.models.item import Item
from src.repositories.base import BaseRepository


class ItemRepo(BaseRepository[Item]):
    def __init__(self, session: AsyncSession):
        super().__init__(Item, session)


# --- Create ---


@pytest.mark.asyncio
async def test_create(session: AsyncSession):
    """create 후 id가 할당되고 필드가 올바른지 확인."""
    repo = ItemRepo(session)
    item = await repo.create(name="test-item", description="desc")
    assert item.id is not None
    assert item.name == "test-item"
    assert item.description == "desc"


@pytest.mark.asyncio
async def test_create_without_optional_field(session: AsyncSession):
    """description 없이 생성 가능한지 확인."""
    repo = ItemRepo(session)
    item = await repo.create(name="no-desc")
    assert item.id is not None
    assert item.description is None


# --- Get ---


@pytest.mark.asyncio
async def test_get_existing(session: AsyncSession):
    """존재하는 항목 조회."""
    repo = ItemRepo(session)
    created = await repo.create(name="find-me")
    found = await repo.get(created.id)
    assert found is not None
    assert found.id == created.id
    assert found.name == "find-me"


@pytest.mark.asyncio
async def test_get_not_found(session: AsyncSession):
    """존재하지 않는 id 조회 시 None 반환."""
    repo = ItemRepo(session)
    found = await repo.get(9999)
    assert found is None


# --- Get Multi (페이지네이션) ---


@pytest.mark.asyncio
async def test_get_multi(session: AsyncSession):
    """다건 조회 + offset/limit 동작 확인."""
    repo = ItemRepo(session)
    for i in range(5):
        await repo.create(name=f"item-{i}")

    # 전체 조회
    all_items = await repo.get_multi(offset=0, limit=10)
    assert len(all_items) == 5

    # offset/limit 페이지네이션
    page = await repo.get_multi(offset=2, limit=2)
    assert len(page) == 2


@pytest.mark.asyncio
async def test_get_multi_empty(session: AsyncSession):
    """데이터가 없을 때 빈 리스트 반환."""
    repo = ItemRepo(session)
    items = await repo.get_multi()
    assert items == []


# --- Count ---


@pytest.mark.asyncio
async def test_count(session: AsyncSession):
    """전체 개수 조회."""
    repo = ItemRepo(session)
    assert await repo.count() == 0

    await repo.create(name="a")
    await repo.create(name="b")
    assert await repo.count() == 2


# --- Update ---


@pytest.mark.asyncio
async def test_update(session: AsyncSession):
    """필드 업데이트 후 값 확인."""
    repo = ItemRepo(session)
    item = await repo.create(name="original", description="old")

    updated = await repo.update(item, name="changed", description="new")
    assert updated.name == "changed"
    assert updated.description == "new"
    assert updated.id == item.id


@pytest.mark.asyncio
async def test_update_partial(session: AsyncSession):
    """일부 필드만 업데이트 시 나머지 필드는 유지."""
    repo = ItemRepo(session)
    item = await repo.create(name="keep-this", description="change-this")

    updated = await repo.update(item, description="changed")
    assert updated.name == "keep-this"
    assert updated.description == "changed"


# --- Delete ---


@pytest.mark.asyncio
async def test_delete(session: AsyncSession):
    """삭제 후 조회 시 None 반환."""
    repo = ItemRepo(session)
    item = await repo.create(name="delete-me")
    item_id = item.id

    await repo.delete(item)
    assert await repo.get(item_id) is None


@pytest.mark.asyncio
async def test_delete_decreases_count(session: AsyncSession):
    """삭제 후 count 감소 확인."""
    repo = ItemRepo(session)
    item = await repo.create(name="temp")
    assert await repo.count() == 1

    await repo.delete(item)
    assert await repo.count() == 0
