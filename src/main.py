from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.configs import settings
from src.core.exceptions import register_exception_handlers
from src.core.logging import setup_logging
from src.core.middlewares import register_middlewares
from src.views.health import router as health_router
from src.views.v1.router import v1_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """앱 시작/종료 시 실행되는 생명주기 핸들러.

    - 시작: 로깅 설정 등 초기화
    - 종료: DB 커넥션 풀 정리 등 cleanup
    """
    # --- Startup ---
    setup_logging()
    yield
    # --- Shutdown ---
    from src.core.database import reader_engine, writer_engine

    await writer_engine.dispose()
    await reader_engine.dispose()


def create_app() -> FastAPI:
    """FastAPI 앱 팩토리.

    앱 생성 → 미들웨어 등록 → 예외 핸들러 등록 → 라우터 등록 순서로 구성합니다.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    # 미들웨어 (CORS, 요청 로깅)
    register_middlewares(app)

    # 예외 핸들러
    register_exception_handlers(app)

    # 라우터
    app.include_router(health_router)
    app.include_router(v1_router)

    return app


# uvicorn이 참조하는 app 인스턴스
app = create_app()
