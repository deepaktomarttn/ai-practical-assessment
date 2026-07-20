"""Ticket status transition rules.

Allowed paths:
  Open → In Progress → Resolved → Closed
  Open / In Progress → Cancelled

Closed and Cancelled are terminal — no further transitions are permitted.
Keep in sync with ``src/frontend/src/utils/statusTransitions.js``.
"""

from app.exceptions import ConflictError
from app.models.enums import TicketStatus

_ALLOWED_TRANSITIONS: set[tuple[TicketStatus, TicketStatus]] = {
    (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
    (TicketStatus.OPEN, TicketStatus.CANCELLED),
    (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
    (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
    (TicketStatus.RESOLVED, TicketStatus.CLOSED),
}


def is_valid_transition(current: TicketStatus, target: TicketStatus) -> bool:
    """Return True when transitioning from current to target is allowed."""
    return not current.is_terminal and (current, target) in _ALLOWED_TRANSITIONS


def get_allowed_target_statuses(current: TicketStatus) -> frozenset[TicketStatus]:
    """Return the set of statuses reachable from the current status."""
    if current.is_terminal:
        return frozenset()
    return frozenset(
        target for source, target in _ALLOWED_TRANSITIONS if source == current
    )


def assert_valid_status_transition(current: TicketStatus, target: TicketStatus) -> None:
    """Raise ConflictError when the requested status transition is not allowed."""
    if not is_valid_transition(current, target):
        raise ConflictError(
            f"Invalid status transition from '{current.value}' to '{target.value}'."
        )
