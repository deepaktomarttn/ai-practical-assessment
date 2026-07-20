"""Persistence layer for tickets."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Comment, Ticket, TicketPriority, TicketStatus
from app.repositories.base import BaseRepository

SORT_COLUMN_MAP = {
    "created_at": Ticket.created_at,
    "updated_at": Ticket.updated_at,
    "priority": Ticket.priority,
    "status": Ticket.status,
}


@dataclass
class TicketSearchCriteria:
    """Filter and sort options for ticket list queries."""

    q: str | None = None
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_to_id: int | None = None
    unassigned: bool = False
    created_by_id: int | None = None
    sort_by: str = "created_at"
    sort_order: str = "desc"


class TicketRepository(BaseRepository[Ticket]):
    """Repository for ticket CRUD and search queries."""

    model = Ticket

    def __init__(self, db: Session) -> None:
        super().__init__(db)

    def get_by_id_with_details(self, ticket_id: int) -> Ticket | None:
        """Return a ticket with assignee, creator, comments, and comment authors loaded."""
        statement = (
            select(Ticket)
            .where(Ticket.id == ticket_id)
            .options(
                joinedload(Ticket.assignee),
                joinedload(Ticket.creator),
                selectinload(Ticket.comments).joinedload(Comment.author),
            )
        )
        return self._db.scalar(statement)

    def list_with_summary(self, criteria: TicketSearchCriteria | None = None) -> list[Ticket]:
        """Return tickets matching search criteria with assignee and creator loaded."""
        statement = (
            select(Ticket)
            .options(
                joinedload(Ticket.assignee),
                joinedload(Ticket.creator),
            )
        )
        statement = self._apply_search_criteria(statement, criteria or TicketSearchCriteria())
        return list(self._db.scalars(statement).unique().all())

    def list_by_created_by(self, created_by_id: int) -> list[Ticket]:
        """Return tickets created by a specific user (for CSV export)."""
        criteria = TicketSearchCriteria(created_by_id=created_by_id, sort_by="created_at", sort_order="desc")
        return self.list_with_summary(criteria)

    def _apply_search_criteria(self, statement: Select, criteria: TicketSearchCriteria) -> Select:
        if criteria.q:
            pattern = f"%{criteria.q}%"
            statement = statement.where(
                or_(
                    Ticket.title.ilike(pattern),
                    Ticket.description.ilike(pattern),
                )
            )

        if criteria.status is not None:
            statement = statement.where(Ticket.status == criteria.status)

        if criteria.priority is not None:
            statement = statement.where(Ticket.priority == criteria.priority)

        if criteria.unassigned:
            statement = statement.where(Ticket.assigned_to_id.is_(None))
        elif criteria.assigned_to_id is not None:
            statement = statement.where(Ticket.assigned_to_id == criteria.assigned_to_id)

        if criteria.created_by_id is not None:
            statement = statement.where(Ticket.created_by_id == criteria.created_by_id)

        sort_column = SORT_COLUMN_MAP.get(criteria.sort_by, Ticket.created_at)
        if criteria.sort_order == "asc":
            statement = statement.order_by(sort_column.asc())
        else:
            statement = statement.order_by(sort_column.desc())

        return statement

    def touch_updated_at(self, ticket: Ticket, updated_at: datetime | None = None) -> Ticket:
        """Update the ticket's updated_at timestamp without changing other fields."""
        from datetime import timezone

        ticket.updated_at = updated_at or datetime.now(timezone.utc).replace(tzinfo=None)
        self._db.add(ticket)
        self._db.flush()
        self._db.refresh(ticket)
        return ticket
