"""Persistence layer for tickets."""

from datetime import datetime

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Comment, Ticket
from app.repositories.base import BaseRepository
from app.repositories.ticket_search import TicketSearchCriteria, apply_ticket_search_filters

SORT_COLUMN_MAP = {
    "created_at": Ticket.created_at,
    "updated_at": Ticket.updated_at,
    "priority": Ticket.priority,
    "status": Ticket.status,
}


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
        # joinedload on collections can duplicate rows; unique() deduplicates ORM results.
        return list(self._db.scalars(statement).unique().all())

    def list_by_created_by(self, created_by_id: int) -> list[Ticket]:
        """Return tickets created by a specific user (for CSV export)."""
        criteria = TicketSearchCriteria(created_by_id=created_by_id, sort_by="created_at", sort_order="desc")
        return self.list_with_summary(criteria)

    def _apply_search_criteria(self, statement: Select, criteria: TicketSearchCriteria) -> Select:
        statement = apply_ticket_search_filters(statement, criteria)

        sort_column = SORT_COLUMN_MAP.get(criteria.sort_by, Ticket.created_at)
        if criteria.sort_order == "asc":
            statement = statement.order_by(sort_column.asc())
        else:
            statement = statement.order_by(sort_column.desc())

        return statement

    def touch_updated_at(self, ticket: Ticket, updated_at: datetime | None = None) -> Ticket:
        """Bump ``updated_at`` without a field update (e.g. after status change).

        Status-only PATCH requests do not trigger SQLAlchemy ``onupdate`` on other
        columns, so the service calls this explicitly after valid transitions.
        """
        from datetime import timezone

        ticket.updated_at = updated_at or datetime.now(timezone.utc).replace(tzinfo=None)
        self._db.add(ticket)
        self._db.flush()
        self._db.refresh(ticket)
        return ticket
