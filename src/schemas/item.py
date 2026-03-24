from datetime import datetime

from pydantic import BaseModel

# --- Request ---


class ItemCreate(BaseModel):
    """Item 생성 요청."""

    name: str
    description: str | None = None


class ItemUpdate(BaseModel):
    """Item 수정 요청. 모든 필드 Optional."""

    name: str | None = None
    description: str | None = None


# --- Response ---


class ItemResponse(BaseModel):
    """Item 단건 응답."""

    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
