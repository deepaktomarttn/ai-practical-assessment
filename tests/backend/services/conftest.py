"""Shared fixtures for isolated service-layer unit tests.

Repositories and the database session are mocked so these tests exercise
business logic without touching SQLite.
"""

from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.models import Ticket, TicketPriority, TicketStatus, User, UserRole
from app.services import CommentService, TicketService
from factories import make_ticket


@pytest.fixture
def mock_db() -> MagicMock:
    """Stand-in SQLAlchemy session; only commit() is asserted in service tests."""
    return MagicMock()


@pytest.fixture
def alice() -> User:
    return User(id=1, name="Alice Agent", email="alice@example.com", role=UserRole.AGENT)


@pytest.fixture
def bob() -> User:
    return User(id=2, name="Bob Admin", email="bob@example.com", role=UserRole.ADMIN)


@pytest.fixture
def mock_user_service(alice: User, bob: User) -> MagicMock:
    users = {alice.id: alice, bob.id: bob}
    service = MagicMock()
    service.require_user.side_effect = lambda user_id: _require_user(users, user_id)
    return service


@pytest.fixture
def mock_ticket_repo() -> MagicMock:
    return MagicMock()


@pytest.fixture
def mock_comment_repo() -> MagicMock:
    return MagicMock()


@pytest.fixture
def open_ticket(alice: User, bob: User) -> Ticket:
    return make_ticket(
        ticket_id=10,
        title="Login issue",
        description="Cannot log in",
        priority=TicketPriority.HIGH,
        status=TicketStatus.OPEN,
        creator=alice,
        assignee=bob,
    )


@pytest.fixture
def ticket_service(
    mock_db: MagicMock,
    mock_ticket_repo: MagicMock,
    mock_user_service: MagicMock,
) -> TicketService:
    service = TicketService(mock_db)
    service._tickets = mock_ticket_repo
    service._users = mock_user_service
    return service


@pytest.fixture
def comment_service(
    mock_db: MagicMock,
    mock_ticket_repo: MagicMock,
    mock_comment_repo: MagicMock,
    mock_user_service: MagicMock,
) -> CommentService:
    service = CommentService(mock_db)
    service._tickets = mock_ticket_repo
    service._comments = mock_comment_repo
    service._users = mock_user_service
    return service


def _require_user(users: dict[int, User], user_id: int) -> User:
    from app.exceptions import NotFoundError

    user = users.get(user_id)
    if user is None:
        raise NotFoundError(f"User with id {user_id} not found")
    return user
