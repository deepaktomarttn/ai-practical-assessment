"""Pydantic schemas for ticket data."""

from datetime import datetime

from pydantic import Field, field_validator, model_validator

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.base import CamelModel
from app.schemas.comment import CommentResponse
from app.schemas.user import UserSummary


def _strip_non_empty(value: str, field_name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must not be empty")
    return stripped


class TicketCreateRequest(CamelModel):
    """Request body for creating a new ticket."""

    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    priority: TicketPriority
    assigned_to_id: int | None = Field(default=None, alias="assignedToId")

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_required_text(cls, value: str, info) -> str:
        if not isinstance(value, str):
            raise ValueError(f"{info.field_name} must be a string")
        return _strip_non_empty(value, info.field_name)


class TicketUpdateRequest(CamelModel):
    """Request body for updating ticket fields (not status)."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, min_length=1)
    priority: TicketPriority | None = None
    assigned_to_id: int | None = Field(default=None, alias="assignedToId")

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_optional_text(cls, value: str | None, info) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError(f"{info.field_name} must be a string")
        return _strip_non_empty(value, info.field_name)

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "TicketUpdateRequest":
        if not any(
            value is not None
            for value in (self.title, self.description, self.priority, self.assigned_to_id)
        ):
            raise ValueError("At least one field must be provided")
        return self


class TicketStatusUpdateRequest(CamelModel):
    """Request body for changing ticket status via the state machine."""

    status: TicketStatus


class TicketSummaryResponse(CamelModel):
    """Ticket representation for list and search results."""

    id: int
    title: str
    priority: TicketPriority
    status: TicketStatus
    assignee: UserSummary | None = None
    created_by: UserSummary = Field(alias="createdBy")
    created_at: datetime
    updated_at: datetime


class TicketDetailResponse(TicketSummaryResponse):
    """Full ticket representation including description and comments."""

    description: str
    comments: list[CommentResponse] = Field(default_factory=list)
