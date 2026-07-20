"""Shared enumeration types for ORM models and API schemas."""

import enum


class UserRole(str, enum.Enum):
    """Role assigned to a seeded user."""

    AGENT = "agent"
    ADMIN = "admin"


class TicketPriority(str, enum.Enum):
    """Priority level for a support ticket."""

    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TicketStatus(str, enum.Enum):
    """Lifecycle status of a support ticket."""

    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"

    @property
    def is_terminal(self) -> bool:
        """Return True when no further status transitions are allowed."""
        return self in {TicketStatus.CLOSED, TicketStatus.CANCELLED}
