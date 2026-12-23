
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    field_validator,
)

Category = Literal["hardware", "software", "access", "other"]

RecordStatus = Literal[
    "new",
    "in_review",
    "approved",
    "fulfilled",
    "rejected",
]


class RecordCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=3, max_length=120)
    owner: str = Field(min_length=1, max_length=80)
    category: Category
    description: str = Field(default="", max_length=2000)

    @field_validator("title", "owner", "description", mode="before")
    @classmethod
    def trim_whitespace(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip()
        return value


class RecordUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    owner: str | None = Field(default=None, min_length=1, max_length=80)
    category: Category | None = None

    @field_validator(
        "title",
        "owner",
        "description",
        "category",
        mode="before",
    )
    @classmethod
    def trim_whitespace(cls, value: object) -> object:
        if value is None:
            raise ValueError("Field cannot be null")
        if isinstance(value, str):
            return value.strip()
        return value


class TransitionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: RecordStatus


class RecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    owner: str
    category: Category
    status: RecordStatus
    created_at: datetime
    updated_at: datetime

    @field_serializer("created_at", "updated_at")
    def serialize_timestamp(self, value: datetime) -> str:
        return value.isoformat().replace("+00:00", "Z")


class RecordListResponse(BaseModel):
    items: list[RecordResponse]
    total: int
    limit: int
    offset: int


class HealthResponse(BaseModel):
    status: str
