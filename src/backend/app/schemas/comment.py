"""Pydantic schemas for comment data."""

from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.base import CamelModel
from app.schemas.user import UserSummary


class CommentCreateRequest(CamelModel):
    """Request body for adding a comment to a ticket."""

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
