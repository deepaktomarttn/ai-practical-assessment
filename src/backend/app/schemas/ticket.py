"""Pydantic schemas for ticket data."""

from datetime import date, datetime
from typing import Literal

from pydantic import ConfigDict, Field, field_validator, model_validator
from pydantic.alias_generators import to_camel

from app.models.enums import TicketPriority, TicketStatus
from app.schemas.base import CamelModel
from app.schemas.comment import CommentResponse
from app.schemas.user import UserSummary

_FORBID_EXTRA_FIELDS = ConfigDict(
    populate_by_name=True,
    alias_generator=to_camel,
    from_attributes=True,
    extra="forbid",
)


def _strip_non_empty(value: str, field_name: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{field_name} must not be empty")
    return stripped


class TicketCreateRequest(CamelModel):
    """Request body for creating a new ticket."""

    model_config = _FORBID_EXTRA_FIELDS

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

    model_config = _FORBID_EXTRA_FIELDS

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
        # model_fields_set (not truthiness) allows assignedToId: null to unassign.
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self


class TicketStatusUpdateRequest(CamelModel):
    """Request body for changing ticket status via the state machine."""

    model_config = _FORBID_EXTRA_FIELDS

    status: TicketStatus


class TicketListQueryParams(CamelModel):
    """Query parameters for listing and searching tickets.

    ``title`` and ``q`` are separate filters: title-only vs keyword (title +
    description). The UI currently sends ``title``; backend keyword search uses
    ``q``.
    """

    title: str | None = Field(default=None, min_length=1)
    q: str | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: int | None = Field(default=None, alias="assignedToId", ge=1)
    unassigned: bool = False
    created_by_id: int | None = Field(default=None, alias="createdById", ge=1)
    created_from: date | None = Field(default=None, alias="createdFrom")
    created_to: date | None = Field(default=None, alias="createdTo")
    sort: Literal["createdAt", "updatedAt", "priority", "status"] = "createdAt"
    order: Literal["asc", "desc"] = "desc"

    @field_validator("title", "q", mode="before")
    @classmethod
    def strip_optional_search_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise ValueError("search text must be a string")
        stripped = value.strip()
        return stripped or None

    @model_validator(mode="after")
    def validate_filter_combination(self) -> "TicketListQueryParams":
        if self.unassigned and self.assigned_to_id is not None:
            raise ValueError("unassigned and assignedToId cannot be used together")
        if self.created_from and self.created_to and self.created_to < self.created_from:
            raise ValueError("createdTo must be on or after createdFrom")
        return self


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
