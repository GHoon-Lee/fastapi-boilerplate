import time
import uuid

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from src.core.configs import settings

logger = structlog.stdlib.get_logger()


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """모든 요청/응답을 구조화된 로그로 기록합니다.

    - request_id를 생성하여 로그에 바인딩
    - method, path, status_code, duration_ms를 기록
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        request_id = str(uuid.uuid4())[:8]
        # structlog contextvars에 request_id 바인딩 → 이 요청 내 모든 로그에 포함
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id)

        start_time = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

        await logger.ainfo(
            "request",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
        )

        # 응답 헤더에 request_id 포함 (디버깅 편의)
        response.headers["X-Request-ID"] = request_id
        return response


def register_middlewares(app: FastAPI) -> None:
    """미들웨어를 등록합니다. (등록 순서 = 실행 역순)"""

    # 요청 로깅 미들웨어
    app.add_middleware(RequestLoggingMiddleware)

    # CORS 미들웨어
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
