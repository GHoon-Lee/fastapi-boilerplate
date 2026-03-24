import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from sqlalchemy.engine import make_url

from src.core.configs import settings
# 모든 모델을 import해야 Alembic이 테이블을 감지합니다.
# 새 모델 추가 시 여기에 import를 추가하세요.
from src.models.base import Base
from src.models.item import Item  # noqa: F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# async 드라이버를 sync로 변환 (e.g. postgresql+asyncpg → postgresql)
sync_url = make_url(settings.DATABASE_WRITER_URL).set(drivername="postgresql")
config.set_main_option("sqlalchemy.url", str(sync_url))

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """오프라인 모드: SQL만 생성."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """온라인 모드: async 엔진으로 마이그레이션 실행."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        # async 드라이버로 복원
        url=settings.DATABASE_WRITER_URL,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
