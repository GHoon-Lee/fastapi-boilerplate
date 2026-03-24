from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import ReaderSession, WriterSession


async def get_writer_session() -> AsyncGenerator[AsyncSession, None]:
    """쓰기용 DB 세션을 주입합니다. (INSERT, UPDATE, DELETE)"""
    async with WriterSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_reader_session() -> AsyncGenerator[AsyncSession, None]:
    """읽기용 DB 세션을 주입합니다. (SELECT)"""
    async with ReaderSession() as session:
        yield session
