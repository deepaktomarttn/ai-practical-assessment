"""Test data factories for service-layer unit tests."""

from __future__ import annotations

from datetime import datetime, timezone

from app.models import Comment, Ticket, TicketPriority, TicketStatus, User

UTC_NOW = datetime(2026, 7, 20, 12, 0, 0, tzinfo=timezone.utc)


def make_ticket(
    *,
    ticket_id: int,
    title: str,
    description: str,
    priority: TicketPriority,
    status: TicketStatus,
    creator: User,
    assignee: User | None = None,
) -> Ticket:
    ticket = Ticket(
        id=ticket_id,
        title=title,
        description=description,
        priority=priority,
        status=status,
        assigned_to_id=assignee.id if assignee else None,
        created_by_id=creator.id,
        created_at=UTC_NOW,
        updated_at=UTC_NOW,
    )
    ticket.creator = creator
    ticket.assignee = assignee
    ticket.comments = []
    return ticket


def make_comment(
    *,
    comment_id: int,
    ticket_id: int,
    message: str,
    author: User,
) -> Comment:
    comment = Comment(
        id=comment_id,
        ticket_id=ticket_id,
        message=message,
        created_by_id=author.id,
        created_at=UTC_NOW,
    )
    comment.author = author
    return comment
