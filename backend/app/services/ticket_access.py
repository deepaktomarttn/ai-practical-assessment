"""Ticket visibility rules for assistant tools and MCP (enforced server-side)."""

from app.models.ticket import Ticket
from app.models.user import User


def user_can_view_ticket(user: User, ticket: Ticket) -> bool:
    """Return True when the user may read this ticket."""
    role = user.role.lower()
    # Support agents and admins may look up any ticket (matches open ticket detail in the UI).
    if role in {"admin", "agent"}:
        return True
    if ticket.created_by == user.id:
        return True
    if ticket.assigned_to is not None and ticket.assigned_to == user.id:
        return True
    return False


def user_can_modify_ticket(user: User, ticket: Ticket) -> bool:
    """Return True when the user may update ticket fields or status."""
    if user.role.lower() == "admin":
        return True
    if ticket.created_by == user.id:
        return True
    if ticket.assigned_to is not None and ticket.assigned_to == user.id:
        return True
    return False