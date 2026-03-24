from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):
    """통일된 API 응답 형식.

    모든 성공 응답은 이 형식을 따릅니다.
    예: {"data": {...}, "message": "ok"}
    """

    data: T
    message: str = "ok"


class PaginatedResponse(BaseModel, Generic[T]):
    """페이지네이션 응답 형식.

    예: {"data": [...], "total": 100, "page": 1, "size": 20}
    """

    data: list[T]
    total: int
    page: int
    size: int


class ErrorResponse(BaseModel):
    """에러 응답 형식."""

    detail: str
    code: str


class PaginationParams(BaseModel):
    """페이지네이션 쿼리 파라미터.

    Depends(PaginationParams)로 주입하여 사용합니다.
    """

    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size
