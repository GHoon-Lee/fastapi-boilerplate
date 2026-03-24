import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = structlog.stdlib.get_logger()


class AppException(Exception):
    """애플리케이션 공통 예외.

    모든 커스텀 예외는 이 클래스를 상속합니다.
    exception_handler에서 통일된 형식으로 응답합니다.
    """

    def __init__(self, status_code: int = 500, code: str = "INTERNAL_ERROR", message: str = "Internal server error"):
        self.status_code = status_code
        self.code = code
        self.message = message


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(status_code=404, code="NOT_FOUND", message=message)


class BadRequestException(AppException):
    def __init__(self, message: str = "Bad request"):
        super().__init__(status_code=400, code="BAD_REQUEST", message=message)


class ConflictException(AppException):
    def __init__(self, message: str = "Conflict"):
        super().__init__(status_code=409, code="CONFLICT", message=message)


def register_exception_handlers(app: FastAPI) -> None:
    """FastAPI 앱에 예외 핸들러를 등록합니다."""

    @app.exception_handler(AppException)
    async def app_exception_handler(_request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message, "code": exc.code},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        await logger.aexception("unhandled exception", exc_info=exc)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "code": "INTERNAL_ERROR"},
        )
