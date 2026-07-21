"""Composable ticket search filters for repository queries.

Filter semantics:
- ``title`` — case-insensitive match on title only.
- ``q`` — keyword search across title AND description.
- ``unassigned`` and ``assigned_to_id`` are mutually exclusive (validated in
  :class:`app.schemas.ticket.TicketListQueryParams`).

All active filters combine with AND logic. Register new filters in
``TICKET_SEARCH_FILTERS`` to extend search without touching the repository.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sqlalchemy import Select, or_

from app.models import Ticket, TicketPriority, TicketStatus

TicketFilter = Callable[[Select, "TicketSearchCriteria"], Select]


@dataclass
class TicketSearchCriteria:
    """Filter and sort options for ticket list queries."""

    title: str | None = None
    q: str | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: int | None = None
    unassigned: bool = False
    created_by_id: int | None = None
    created_from: date | None = None
    created_to: date | None = None
    sort_by: str = "created_at"
    sort_order: str = "desc"


def _ilike_pattern(value: str) -> str:
    return f"%{value}%"


def _filter_title(statement: Select, criteria: TicketSearchCriteria) -> Select:
    """Match title only (used by the current UI search field)."""
    if criteria.title:
        return statement.where(Ticket.title.ilike(_ilike_pattern(criteria.title)))
    return statement


def _filter_keyword(statement: Select, criteria: TicketSearchCriteria) -> Select:
    """Match keyword across title and description (API ``q`` param)."""
    if criteria.q:
        pattern = _ilike_pattern(criteria.q)
        return statement.where(
            or_(
                Ticket.title.ilike(pattern),
                Ticket.description.ilike(pattern),
            )
        )
    return statement


def _filter_status(statement: Select, criteria: TicketSearchCriteria) -> Select:
    if criteria.status is not None:
        return statement.where(Ticket.status == criteria.status)
    return statement


def _filter_priority(statement: Select, criteria: TicketSearchCriteria) -> Select:
    if criteria.priority is not None:
        return statement.where(Ticket.priority == criteria.priority)
    return statement


def _filter_assignee(statement: Select, criteria: TicketSearchCriteria) -> Select:
    if criteria.unassigned:
        return statement.where(Ticket.assigned_to_id.is_(None))
    if criteria.assigned_to_id is not None:
        return statement.where(Ticket.assigned_to_id == criteria.assigned_to_id)
    return statement


def _filter_creator(statement: Select, criteria: TicketSearchCriteria) -> Select:
    if criteria.created_by_id is not None:
        return statement.where(Ticket.created_by_id == criteria.created_by_id)
    return statement


def _filter_created_date_range(statement: Select, criteria: TicketSearchCriteria) -> Select:
    """Inclusive created_at range using calendar dates (createdFrom / createdTo)."""
    if criteria.created_from is not None:
        start = datetime.combine(criteria.created_from, time.min)
        statement = statement.where(Ticket.created_at >= start)
    if criteria.created_to is not None:
        exclusive_end = datetime.combine(criteria.created_to + timedelta(days=1), time.min)
        statement = statement.where(Ticket.created_at < exclusive_end)
    return statement


TICKET_SEARCH_FILTERS: tuple[TicketFilter, ...] = (
    _filter_title,
    _filter_keyword,
    _filter_status,
    _filter_priority,
    _filter_assignee,
    _filter_creator,
    _filter_created_date_range,
)


def apply_ticket_search_filters(
    statement: Select,
    criteria: TicketSearchCriteria,
) -> Select:
    """Apply all registered search filters using AND logic."""
    for apply_filter in TICKET_SEARCH_FILTERS:
        statement = apply_filter(statement, criteria)
    return statement
