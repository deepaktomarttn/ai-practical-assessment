"""Pydantic schemas for comment data."""

from datetime import datetime

from pydantic import ConfigDict, Field, field_validator
from pydantic.alias_generators import to_camel

from app.schemas.base import CamelModel
from app.schemas.user import UserSummary

_FORBID_EXTRA_FIELDS = ConfigDict(
    populate_by_name=True,
    alias_generator=to_camel,
    from_attributes=True,
    extra="forbid",
)


class CommentCreateRequest(CamelModel):
    """Request body for adding a comment to a ticket."""

    model_config = _FORBID_EXTRA_FIELDS

    message: str = Field(min_length=1)

    @field_validator("message", mode="before")
    @classmethod
    def strip_message(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("message must be a string")
        stripped = value.strip()
        if not stripped:
            raise ValueError("message must not be empty")
        return stripped


class CommentResponse(CamelModel):
    """Comment representation returned in ticket detail responses."""

    id: int
    ticket_id: int = Field(alias="ticketId")
    message: str
    created_by: UserSummary = Field(alias="createdBy")
    created_at: datetime
