from sqlalchemy.ext.asyncio import AsyncSession

from src.models.item import Item
from src.repositories.base import BaseRepository


class ItemRepository(BaseRepository[Item]):
    """Item 리포지토리.

    Item 모델에 특화된 쿼리가 필요하면 이곳에 메서드를 추가하세요.
    기본 CRUD는 BaseRepository에서 상속받습니다.
    """

    def __init__(self, session: AsyncSession):
        super().__init__(Item, session)
