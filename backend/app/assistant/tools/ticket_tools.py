"""Authorized ticket operations for the assistant and MCP server."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy.orm import Session

from app.core.exceptions import (
    InvalidStatusTransitionError,
    TicketNotFoundError,
)
from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.comment_repository import CommentRepository
from app.repositories.ticket_repository import TicketRepository
from app.repositories.user_repository import UserRepository
from app.schemas.comment import CommentCreate, CommentRead
from app.schemas.ticket import (
    Priority,
    TicketCreate,
    TicketDetail,
    TicketFilters,
    TicketRead,
    TicketStatus,
    TicketUpdate,
)
from app.services.comment_service import CommentService
from app.services.ticket_access import user_can_modify_ticket, user_can_view_ticket
from app.services.ticket_service import TicketService
from app.services.user_service import UserService


class ToolExecutionError(Exception):
    """Raised when a tool cannot run (validation, authorization, etc.)."""

    def __init__(self, message: str, *, retryable: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable


def _normalize_priority(raw: str) -> str:
    cleaned = raw.strip().lower()
    aliases = {
        "med": "medium",
        "critical": "high",
        "crit": "high",
        "p1": "high",
        "p2": "high",
        "p3": "medium",
        "p4": "low",
    }
    cleaned = aliases.get(cleaned, cleaned)
    try:
        return Priority(cleaned).value
    except ValueError as exc:
        msg = f"Invalid priority '{raw}'. Use low, medium, or high."
        raise ToolExecutionError(msg) from exc


def _ticket_service(db: Session) -> TicketService:
    return TicketService(
        TicketRepository(db),
        UserRepository(db),
        db,
    )


def _comment_service(db: Session) -> CommentService:
    return CommentService(
        CommentRepository(db),
        TicketRepository(db),
        UserRepository(db),
        db,
    )


@dataclass
class TicketTools:
    """Ticket tools bound to one authenticated user id."""

    db: Session
    user_id: int

    def _user(self) -> User:
        return UserService(UserRepository(self.db)).require_user(self.user_id)

    def _require_visible_ticket(self, ticket_id: int) -> Ticket:
        service = _ticket_service(self.db)
        try:
            ticket = service.get(ticket_id)
        except TicketNotFoundError as exc:
            raise ToolExecutionError(str(exc.detail)) from exc
        user = self._user()
        if not user_can_view_ticket(user, ticket):
            raise ToolExecutionError(
                f"You are not allowed to access ticket #{ticket_id}."
            )
        return ticket

    def _require_modifiable_ticket(self, ticket_id: int) -> Ticket:
        ticket = self._require_visible_ticket(ticket_id)
        user = self._user()
        if not user_can_modify_ticket(user, ticket):
            raise ToolExecutionError(
                f"You are not allowed to modify ticket #{ticket_id}."
            )
        return ticket

    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]:
        ticket = self._require_visible_ticket(ticket_id)
        detail = TicketDetail.model_validate(ticket)
        return detail.model_dump(mode="json")

    def search_tickets(self, query: str) -> list[dict[str, Any]]:
        service = _ticket_service(self.db)
        filters = TicketFilters(q=query.strip() or None)
        items, _total = service.list(filters, skip=0, limit=25)
        user = self._user()
        visible: list[dict[str, Any]] = []
        for ticket in items:
            if user_can_view_ticket(user, ticket):
                visible.append(
                    TicketRead.model_validate(ticket).model_dump(mode="json")
                )
        return visible

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        if not confirmed:
            raise ToolExecutionError(
                "Ticket creation requires explicit user confirmation before execution.",
                retryable=True,
            )
        prio = _normalize_priority(priority)
        body = TicketCreate(
            title=title,
            description=description,
            priority=Priority(prio),
        )
        ticket = _ticket_service(self.db).create(body, created_by=self.user_id)
        return TicketRead.model_validate(ticket).model_dump(mode="json")

    def add_ticket_comment(self, ticket_id: int, comment: str) -> dict[str, Any]:
        self._require_visible_ticket(ticket_id)
        created = _comment_service(self.db).add_comment(
            ticket_id,
            CommentCreate(message=comment),
            created_by=self.user_id,
        )
        return CommentRead.model_validate(created).model_dump(mode="json")

    def update_ticket(
        self,
        ticket_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        if not confirmed:
            raise ToolExecutionError(
                "Ticket field updates require explicit user confirmation.",
                retryable=True,
            )
        self._require_modifiable_ticket(ticket_id)
        updates: dict[str, Any] = {}
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if priority is not None:
            updates["priority"] = Priority(_normalize_priority(priority))
        if not updates:
            raise ToolExecutionError(
                "At least one field (title, description, or priority) is required."
            )
        body = TicketUpdate(**updates)
        ticket = _ticket_service(self.db).update_fields(ticket_id, body)
        return TicketRead.model_validate(ticket).model_dump(mode="json")

    def update_ticket_status(
        self,
        ticket_id: int,
        status: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        if not confirmed:
            raise ToolExecutionError(
                "Status changes require explicit user confirmation.",
                retryable=True,
            )
        self._require_modifiable_ticket(ticket_id)
        try:
            new_status = TicketStatus(status.strip())
        except ValueError as exc:
            raise ToolExecutionError(f"Invalid status '{status}'.") from exc
        try:
            ticket = _ticket_service(self.db).transition_status(ticket_id, new_status)
        except InvalidStatusTransitionError as exc:
            raise ToolExecutionError(str(exc.detail)) from exc
        return TicketRead.model_validate(ticket).model_dump(mode="json")
