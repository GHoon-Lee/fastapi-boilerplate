from datetime import datetime

from pydantic import BaseModel, Field

# --- Request ---


class ItemCreate(BaseModel):
    """Item 생성 요청."""

    name: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)


class ItemUpdate(BaseModel):
    """Item 수정 요청. 모든 필드 Optional."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)


# --- Response ---


class ItemResponse(BaseModel):
    """Item 단건 응답."""

    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
