import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.dependencies import get_reader_session, get_writer_session
from src.main import app
from src.models.base import Base

test_engine = create_async_engine("sqlite+aiosqlite://", echo=True)

TestSession = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(autouse=True)
async def setup_db():
    """각 테스트마다 테이블을 생성/삭제합니다."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def session():
    """테스트용 DB 세션."""
    async with TestSession() as session:
        yield session


@pytest.fixture
async def client():
    """테스트용 비동기 HTTP 클라이언트.

    앱의 DB 의존성을 테스트용 SQLite 세션으로 교체합니다.
    """

    async def _test_session():
        async with TestSession() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    app.dependency_overrides[get_writer_session] = _test_session
    app.dependency_overrides[get_reader_session] = _test_session

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()
