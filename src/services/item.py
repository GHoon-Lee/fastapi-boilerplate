from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import NotFoundException
from src.models.item import Item
from src.repositories.item import ItemRepository
from src.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    """Item 비즈니스 로직 레이어.

    View에서 직접 Repository를 호출하지 않고,
    Service를 통해 비즈니스 로직을 처리합니다.
    """

    def __init__(self, writer_session: AsyncSession, reader_session: AsyncSession):
        # write 작업용 리포지토리
        self._writer_repo = ItemRepository(writer_session)
        # read 작업용 리포지토리
        self._reader_repo = ItemRepository(reader_session)

    async def get_item(self, item_id: int) -> Item:
        """단건 조회. 없으면 404."""
        item = await self._reader_repo.get(item_id)
        if not item:
            raise NotFoundException(message=f"Item(id={item_id}) not found")
        return item

    async def get_items(self, offset: int = 0, limit: int = 20) -> tuple[list[Item], int]:
        """다건 조회 + 전체 카운트. (페이지네이션용)"""
        items = await self._reader_repo.get_multi(offset=offset, limit=limit)
        total = await self._reader_repo.count()
        return items, total

    async def create_item(self, data: ItemCreate) -> Item:
        """Item 생성."""
        return await self._writer_repo.create(**data.model_dump())

    async def update_item(self, item_id: int, data: ItemUpdate) -> Item:
        """Item 수정. None이 아닌 필드만 업데이트."""
        item = await self._writer_repo.get(item_id)
        if not item:
            raise NotFoundException(message=f"Item(id={item_id}) not found")
        # exclude_unset: 요청에 포함되지 않은 필드는 제외
        update_data = data.model_dump(exclude_unset=True)
        return await self._writer_repo.update(item, **update_data)

    async def delete_item(self, item_id: int) -> None:
        """Item 삭제."""
        item = await self._writer_repo.get(item_id)
        if not item:
            raise NotFoundException(message=f"Item(id={item_id}) not found")
        await self._writer_repo.delete(item)
