"""Ticket status transition rules."""

from app.exceptions import ConflictError
from app.models.enums import TicketStatus

_ALLOWED_TRANSITIONS: set[tuple[TicketStatus, TicketStatus]] = {
    (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
    (TicketStatus.OPEN, TicketStatus.CANCELLED),
    (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
    (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
    (TicketStatus.RESOLVED, TicketStatus.CLOSED),
}


def assert_valid_status_transition(current: TicketStatus, target: TicketStatus) -> None:
    """Raise ConflictError when the requested status transition is not allowed."""
    if current.is_terminal or (current, target) not in _ALLOWED_TRANSITIONS:
        raise ConflictError(
            f"Invalid status transition from '{current.value}' to '{target.value}'."
        )
