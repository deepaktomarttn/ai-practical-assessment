"""Business logic for ticket operations."""

import csv
import io
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.exceptions import NotFoundError
from app.models import Ticket, TicketPriority, TicketStatus
from app.repositories import TicketRepository, TicketSearchCriteria
from app.schemas import (
    TicketCreateRequest,
    TicketDetailResponse,
    TicketListQueryParams,
    TicketStatusUpdateRequest,
    TicketSummaryResponse,
    TicketUpdateRequest,
)
from app.services.mappers import to_ticket_detail, to_ticket_summary
from app.services.status_machine import assert_valid_status_transition
from app.services.user_service import UserService

SORT_FIELD_MAP = {
    "createdAt": "created_at",
    "updatedAt": "updated_at",
    "priority": "priority",
    "status": "status",
    "created_at": "created_at",
    "updated_at": "updated_at",
}

CSV_FIELDNAMES = [
    "Ticket ID",
    "Title",
    "Priority",
    "Status",
    "Assigned User",
    "Created Date",
    "Updated Date",
]


class TicketService:
    """Service for ticket CRUD, search, status transitions, and export."""

    def __init__(self, db: Session) -> None:
        self._db = db
        self._tickets = TicketRepository(db)
        self._users = UserService(db)

    def create_ticket(
        self,
        created_by_id: int,
        request: TicketCreateRequest,
    ) -> TicketDetailResponse:
        """Create a new ticket in Open status for the given creator."""
        self._users.require_user(created_by_id)
        if request.assigned_to_id is not None:
            self._users.require_user(request.assigned_to_id)

        ticket = self._tickets.add(
            Ticket(
                title=request.title,
                description=request.description,
                priority=request.priority,
                status=TicketStatus.OPEN,
                assigned_to_id=request.assigned_to_id,
                created_by_id=created_by_id,
            )
        )
        self._db.commit()
        return self.get_ticket(ticket.id)

    def search_tickets(self, params: TicketListQueryParams) -> list[TicketSummaryResponse]:
        """Return tickets matching optional search and filter criteria."""
        criteria = TicketSearchCriteria(
            title=params.title,
            q=params.q,
            status=params.status,
            priority=params.priority,
            assigned_to_id=params.assigned_to_id,
            unassigned=params.unassigned,
            created_by_id=params.created_by_id,
            created_from=params.created_from,
            created_to=params.created_to,
            sort_by=SORT_FIELD_MAP.get(params.sort, "created_at"),
            sort_order=params.order,
        )
        tickets = self._tickets.list_with_summary(criteria)
        return [to_ticket_summary(ticket) for ticket in tickets]

    def list_tickets(
        self,
        *,
        title: str | None = None,
        q: str | None = None,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        assigned_to_id: int | None = None,
        unassigned: bool = False,
        created_by_id: int | None = None,
        sort: str = "createdAt",
        order: str = "desc",
    ) -> list[TicketSummaryResponse]:
        """Return tickets matching optional search and filter criteria."""
        return self.search_tickets(
            TicketListQueryParams(
                title=title,
                q=q,
                status=status,
                priority=priority,
                assigned_to_id=assigned_to_id,
                unassigned=unassigned,
                created_by_id=created_by_id,
                sort=sort,
                order=order,
            )
        )

    def get_ticket(self, ticket_id: int) -> TicketDetailResponse:
        """Return full ticket details including comments."""
        ticket = self._require_ticket_with_details(ticket_id)
        return to_ticket_detail(ticket)

    def update_ticket(self, ticket_id: int, request: TicketUpdateRequest) -> TicketDetailResponse:
        """Update ticket fields (excluding status)."""
        ticket = self._require_ticket_with_details(ticket_id)

        if request.title is not None:
            ticket.title = request.title
        if request.description is not None:
            ticket.description = request.description
        if request.priority is not None:
            ticket.priority = request.priority
        if request.assigned_to_id is not None:
            self._users.require_user(request.assigned_to_id)
            ticket.assigned_to_id = request.assigned_to_id
        elif "assigned_to_id" in request.model_fields_set:
            # Explicit null in JSON unassigns; distinguish from "field omitted".
            ticket.assigned_to_id = None

        self._tickets.touch_updated_at(ticket)
        self._db.commit()
        return self.get_ticket(ticket_id)

    def update_status(
        self,
        ticket_id: int,
        request: TicketStatusUpdateRequest,
    ) -> TicketDetailResponse:
        """Transition a ticket to a new status via the state machine."""
        ticket = self._require_ticket_with_details(ticket_id)
        assert_valid_status_transition(ticket.status, request.status)
        ticket.status = request.status
        self._tickets.touch_updated_at(ticket)
        self._db.commit()
        return self.get_ticket(ticket_id)

    def export_csv(self, created_by_id: int) -> str:
        """Export tickets created by the given user as a CSV string.

        Scoped to ``created_by_id`` only (business rule FR-9). The caller must
        pass the same user ID received in the ``X-User-Id`` header.
        """
        self._users.require_user(created_by_id)
        tickets = self._tickets.list_by_created_by(created_by_id)

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for ticket in tickets:
            writer.writerow(
                {
                    "Ticket ID": ticket.id,
                    "Title": ticket.title,
                    "Priority": ticket.priority.value,
                    "Status": ticket.status.value,
                    "Assigned User": ticket.assignee.name if ticket.assignee else "",
                    "Created Date": _format_datetime_utc(ticket.created_at),
                    "Updated Date": _format_datetime_utc(ticket.updated_at),
                }
            )
        return output.getvalue()

    def _require_ticket_with_details(self, ticket_id: int):
        ticket = self._tickets.get_by_id_with_details(ticket_id)
        if ticket is None:
            raise NotFoundError(f"Ticket with id {ticket_id} not found")
        return ticket


def _format_datetime_utc(value: datetime) -> str:
    """Format a datetime as ISO 8601 UTC with a Z suffix."""
    if value.tzinfo is None:
        return value.replace(microsecond=0).isoformat() + "Z"
    utc_value = value.astimezone(timezone.utc).replace(tzinfo=None, microsecond=0)
    return utc_value.isoformat() + "Z"
