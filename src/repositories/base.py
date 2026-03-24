from typing import Generic, TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """제네릭 CRUD 리포지토리.

    모든 DB 접근은 이 클래스를 상속한 리포지토리를 통해 이루어집니다.
    read 작업에는 reader_session, write 작업에는 writer_session을 주입합니다.

    사용 예:
        class ItemRepository(BaseRepository[Item]):
            def __init__(self, session: AsyncSession):
                super().__init__(Item, session)
    """

    def __init__(self, model: type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get(self, id: int) -> ModelType | None:
        """단건 조회."""
        return await self.session.get(self.model, id)

    async def get_multi(self, offset: int = 0, limit: int = 20) -> list[ModelType]:
        """다건 조회 (페이지네이션)."""
        stmt = select(self.model).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count(self) -> int:
        """전체 개수 조회."""
        stmt = select(func.count()).select_from(self.model)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def create(self, **kwargs) -> ModelType:
        """생성."""
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def update(self, instance: ModelType, **kwargs) -> ModelType:
        """수정. 전달된 필드만 업데이트합니다."""
        for key, value in kwargs.items():
            setattr(instance, key, value)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def delete(self, instance: ModelType) -> None:
        """삭제."""
        await self.session.delete(instance)
        await self.session.flush()
