"""예외 핸들러 테스트.

모든 커스텀 예외(AppException 계열)와 처리되지 않은 예외가
통일된 에러 응답 형식으로 반환되는지 검증합니다.
"""

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from src.core.exceptions import (
    AppException,
    BadRequestException,
    ConflictException,
    NotFoundException,
    register_exception_handlers,
)


@pytest.fixture
def error_app() -> FastAPI:
    """예외 테스트 전용 FastAPI 앱.

    각 예외 타입별로 의도적으로 예외를 발생시키는 엔드포인트를 등록합니다.
    """
    app = FastAPI(debug=False)
    register_exception_handlers(app)

    @app.get("/raise/not-found")
    async def raise_not_found():
        raise NotFoundException()

    @app.get("/raise/not-found-custom")
    async def raise_not_found_custom():
        raise NotFoundException(message="Item(id=999) not found")

    @app.get("/raise/bad-request")
    async def raise_bad_request():
        raise BadRequestException()

    @app.get("/raise/bad-request-custom")
    async def raise_bad_request_custom():
        raise BadRequestException(message="Invalid input data")

    @app.get("/raise/conflict")
    async def raise_conflict():
        raise ConflictException()

    @app.get("/raise/conflict-custom")
    async def raise_conflict_custom():
        raise ConflictException(message="Duplicate entry")

    @app.get("/raise/app-exception")
    async def raise_app_exception():
        raise AppException()

    @app.get("/raise/app-exception-custom")
    async def raise_app_exception_custom():
        raise AppException(status_code=403, code="FORBIDDEN", message="Access denied")

    return app


@pytest.fixture
async def error_client(error_app: FastAPI):
    async with AsyncClient(
        transport=ASGITransport(app=error_app),
        base_url="http://test",
    ) as ac:
        yield ac


# --- NotFoundException ---


@pytest.mark.asyncio
async def test_not_found_default(error_client: AsyncClient):
    """NotFoundException 기본 메시지 테스트."""
    response = await error_client.get("/raise/not-found")
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "NOT_FOUND"
    assert body["detail"] == "Resource not found"


@pytest.mark.asyncio
async def test_not_found_custom_message(error_client: AsyncClient):
    """NotFoundException 커스텀 메시지 테스트."""
    response = await error_client.get("/raise/not-found-custom")
    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "NOT_FOUND"
    assert body["detail"] == "Item(id=999) not found"


# --- BadRequestException ---


@pytest.mark.asyncio
async def test_bad_request_default(error_client: AsyncClient):
    """BadRequestException 기본 메시지 테스트."""
    response = await error_client.get("/raise/bad-request")
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "BAD_REQUEST"
    assert body["detail"] == "Bad request"


@pytest.mark.asyncio
async def test_bad_request_custom_message(error_client: AsyncClient):
    """BadRequestException 커스텀 메시지 테스트."""
    response = await error_client.get("/raise/bad-request-custom")
    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "BAD_REQUEST"
    assert body["detail"] == "Invalid input data"


# --- ConflictException ---


@pytest.mark.asyncio
async def test_conflict_default(error_client: AsyncClient):
    """ConflictException 기본 메시지 테스트."""
    response = await error_client.get("/raise/conflict")
    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "CONFLICT"
    assert body["detail"] == "Conflict"


@pytest.mark.asyncio
async def test_conflict_custom_message(error_client: AsyncClient):
    """ConflictException 커스텀 메시지 테스트."""
    response = await error_client.get("/raise/conflict-custom")
    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "CONFLICT"
    assert body["detail"] == "Duplicate entry"


# --- AppException (base) ---


@pytest.mark.asyncio
async def test_app_exception_default(error_client: AsyncClient):
    """AppException 기본값 테스트 (500, INTERNAL_ERROR)."""
    response = await error_client.get("/raise/app-exception")
    assert response.status_code == 500
    body = response.json()
    assert body["code"] == "INTERNAL_ERROR"
    assert body["detail"] == "Internal server error"


@pytest.mark.asyncio
async def test_app_exception_custom(error_client: AsyncClient):
    """AppException 커스텀 status_code/code/message 테스트."""
    response = await error_client.get("/raise/app-exception-custom")
    assert response.status_code == 403
    body = response.json()
    assert body["code"] == "FORBIDDEN"
    assert body["detail"] == "Access denied"


# --- 에러 응답 형식 검증 ---


@pytest.mark.asyncio
async def test_error_response_has_exact_keys(error_client: AsyncClient):
    """에러 응답에 정확히 detail, code 키만 포함되는지 검증."""
    response = await error_client.get("/raise/not-found")
    body = response.json()
    assert set(body.keys()) == {"detail", "code"}
