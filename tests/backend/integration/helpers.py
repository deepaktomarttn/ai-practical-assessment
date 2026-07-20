"""Reusable helpers for FastAPI integration tests."""

from __future__ import annotations

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Comment, Ticket, TicketPriority, TicketStatus, User


def user_header(user: User | int) -> dict[str, str]:
    user_id = user if isinstance(user, int) else user.id
    return {"X-User-Id": str(user_id)}


def create_ticket_via_api(
    client: TestClient,
    user: User | int,
    *,
    title: str = "Integration ticket",
    description: str = "Created via API",
    priority: str = "Medium",
    assigned_to_id: int | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "title": title,
        "description": description,
        "priority": priority,
    }
    if assigned_to_id is not None:
        payload["assignedToId"] = assigned_to_id

    response = client.post(
        "/api/v1/tickets",
        headers=user_header(user),
        json=payload,
    )
    assert response.status_code == 201, response.text
    return response.json()


def seed_sample_tickets(
    db_session: Session,
    alice: User,
    bob: User,
) -> list[Ticket]:
    tickets = [
        Ticket(
            title="Login page error",
            description="Users cannot log in",
            priority=TicketPriority.HIGH,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        ),
        Ticket(
            title="Printer offline",
            description="Office printer not responding",
            priority=TicketPriority.LOW,
            status=TicketStatus.CLOSED,
            created_by_id=bob.id,
        ),
        Ticket(
            title="Email delivery delay",
            description="Login notifications delayed",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.IN_PROGRESS,
            created_by_id=alice.id,
        ),
    ]
    db_session.add_all(tickets)
    db_session.commit()
    for ticket in tickets:
        db_session.refresh(ticket)
    return tickets


def get_ticket_from_db(db_session: Session, ticket_id: int) -> Ticket | None:
    return db_session.scalar(select(Ticket).where(Ticket.id == ticket_id))


def count_tickets(db_session: Session) -> int:
    return len(db_session.scalars(select(Ticket)).all())


def count_comments_for_ticket(db_session: Session, ticket_id: int) -> int:
    return len(
        db_session.scalars(select(Comment).where(Comment.ticket_id == ticket_id)).all()
    )
