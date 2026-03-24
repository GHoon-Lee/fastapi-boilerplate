from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """애플리케이션 설정.

    .env 파일을 기본으로 읽되, 환경변수가 있으면 환경변수가 우선합니다.
    예: DATABASE_WRITER_URL=... 환경변수를 주입하면 .env 값을 오버라이드.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # 환경변수가 .env보다 우선
        extra="ignore",
    )

    # 애플리케이션
    APP_NAME: str = "fastapi-boilerplate"
    DEBUG: bool = False
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # DB - Writer (필수)
    DATABASE_WRITER_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/app"

    # DB - Reader (미설정 시 Writer URL 사용)
    DATABASE_READER_URL: str | None = None

    # CORS 허용 오리진 (기본값 비어있음 — 반드시 환경변수로 설정)
    CORS_ORIGINS: list[str] = []

    @property
    def database_reader_url(self) -> str:
        """Reader URL이 없으면 Writer URL로 폴백."""
        return self.DATABASE_READER_URL or self.DATABASE_WRITER_URL


settings = Settings()
