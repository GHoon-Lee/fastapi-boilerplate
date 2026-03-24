from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.configs import settings

# 커넥션 풀 공통 설정
_pool_options = {
    "pool_size": 20,         # 기본 커넥션 수
    "max_overflow": 10,      # pool_size 초과 시 추가 허용 수 (최대 30)
    "pool_timeout": 30,      # 커넥션 대기 타임아웃 (초)
    "pool_recycle": 3600,    # 커넥션 재활용 주기 (초) — DB idle timeout보다 짧게
    "pool_pre_ping": True,   # 사용 전 커넥션 유효성 검증
}

# Writer 엔진 - INSERT, UPDATE, DELETE 용
writer_engine = create_async_engine(
    settings.DATABASE_WRITER_URL,
    echo=settings.DEBUG,
    **_pool_options,
)

# Reader 엔진 - SELECT 용 (미설정 시 writer로 폴백)
reader_engine = create_async_engine(
    settings.database_reader_url,
    echo=settings.DEBUG,
    **_pool_options,
)

# 세션 팩토리
WriterSession = async_sessionmaker(
    bind=writer_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

ReaderSession = async_sessionmaker(
    bind=reader_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
