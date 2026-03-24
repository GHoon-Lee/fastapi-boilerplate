import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from src.main import app
from src.models.base import Base

# --- 테스트용 SQLite in-memory DB ---

test_engine = create_async_engine(
    "sqlite+aiosqlite://",
    echo=True,
)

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
    """테스트용 DB 세션. 테스트 종료 시 롤백합니다."""
    async with TestSession() as session:
        yield session


# --- HTTP 클라이언트 ---


@pytest.fixture
async def client():
    """테스트용 비동기 HTTP 클라이언트.

    실제 서버를 띄우지 않고 ASGI 앱에 직접 요청합니다.
    """
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
