"""Unit tests for assistant ticket visibility rules."""

from app.models.ticket import Ticket
from app.models.user import User
from app.services.ticket_access import user_can_modify_ticket, user_can_view_ticket


def test_creator_can_view() -> None:
    user = User(id=1, name="A", email="a@example.com", role="agent")
    ticket = Ticket(
        id=10,
        title="t",
        description="d",
        priority="low",
        status="Open",
        created_by=1,
        assigned_to=None,
    )
    assert user_can_view_ticket(user, ticket)


def test_admin_can_view_others() -> None:
    admin = User(id=3, name="C", email="c@example.com", role="admin")
    ticket = Ticket(
        id=10,
        title="t",
        description="d",
        priority="low",
        status="Open",
        created_by=99,
        assigned_to=None,
    )
    assert user_can_view_ticket(admin, ticket)


def test_agent_can_view_others_tickets() -> None:
    user = User(id=2, name="B", email="b@example.com", role="agent")
    ticket = Ticket(
        id=10,
        title="t",
        description="d",
        priority="low",
        status="Open",
        created_by=1,
        assigned_to=None,
    )
    assert user_can_view_ticket(user, ticket)
    assert not user_can_modify_ticket(user, ticket)


def test_agent_can_modify_when_assigned() -> None:
    user = User(id=2, name="B", email="b@example.com", role="agent")
    ticket = Ticket(
        id=10,
        title="t",
        description="d",
        priority="low",
        status="Open",
        created_by=1,
        assigned_to=2,
    )
    assert user_can_modify_ticket(user, ticket)
