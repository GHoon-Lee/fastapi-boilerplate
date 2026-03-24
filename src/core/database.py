from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.core.configs import settings

_pool_options = {
    "pool_size": 20,
    "max_overflow": 10,
    "pool_timeout": 30,
    "pool_recycle": 3600,
    "pool_pre_ping": True,
}

_session_options = {
    "class_": AsyncSession,
    "expire_on_commit": False,
}

writer_engine = create_async_engine(
    settings.DATABASE_WRITER_URL,
    echo=settings.DEBUG,
    **_pool_options,
)

WriterSession = async_sessionmaker(bind=writer_engine, **_session_options)

# Reader URL이 별도로 설정된 경우에만 별도 엔진 생성, 아니면 writer 재사용
if settings.DATABASE_READER_URL:
    reader_engine = create_async_engine(
        settings.DATABASE_READER_URL,
        echo=settings.DEBUG,
        **_pool_options,
    )
    ReaderSession = async_sessionmaker(bind=reader_engine, **_session_options)
else:
    reader_engine = writer_engine
    ReaderSession = WriterSession
