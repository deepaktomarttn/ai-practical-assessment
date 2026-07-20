"""Tests for ticket status transition API routes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Ticket, TicketPriority, TicketStatus, User, UserRole


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(Engine, "connect")
    def enable_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = session_factory()

    alice = User(name="Alice Agent", email="alice@example.com", role=UserRole.AGENT)
    session.add(alice)
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def users(db_session):
    return db_session.scalar(select(User).where(User.email == "alice@example.com"))


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _create_ticket(db_session, user, status=TicketStatus.OPEN):
    ticket = Ticket(
        title="Status workflow ticket",
        description="Testing transitions",
        priority=TicketPriority.MEDIUM,
        status=status,
        created_by_id=user.id,
    )
    db_session.add(ticket)
    db_session.commit()
    return ticket


class TestUpdateTicketStatus:
    @pytest.mark.parametrize(
        ("initial_status", "target_status"),
        [
            (TicketStatus.OPEN, "In Progress"),
            (TicketStatus.OPEN, "Cancelled"),
            (TicketStatus.IN_PROGRESS, "Resolved"),
            (TicketStatus.IN_PROGRESS, "Cancelled"),
            (TicketStatus.RESOLVED, "Closed"),
        ],
    )
    def test_allowed_transitions_return_200(
        self,
        client,
        db_session,
        users,
        initial_status,
        target_status,
    ):
        ticket = _create_ticket(db_session, users, status=initial_status)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": target_status},
        )

        assert response.status_code == 200
        assert response.json()["status"] == target_status

    def test_full_happy_path_lifecycle(self, client, db_session, users):
        ticket = _create_ticket(db_session, users)

        for target in ("In Progress", "Resolved", "Closed"):
            response = client.patch(
                f"/api/v1/tickets/{ticket.id}/status",
                json={"status": target},
            )
            assert response.status_code == 200
            assert response.json()["status"] == target

    def test_invalid_transition_returns_409(self, client, db_session, users):
        ticket = _create_ticket(db_session, users, status=TicketStatus.OPEN)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Resolved"},
        )

        assert response.status_code == 409
        assert response.json() == {
            "detail": "Invalid status transition from 'Open' to 'Resolved'."
        }

    def test_terminal_status_returns_409(self, client, db_session, users):
        ticket = _create_ticket(db_session, users, status=TicketStatus.CLOSED)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Open"},
        )

        assert response.status_code == 409
        assert response.json() == {
            "detail": "Invalid status transition from 'Closed' to 'Open'."
        }

    def test_ticket_not_found_returns_404(self, client):
        response = client.patch(
            "/api/v1/tickets/999/status",
            json={"status": "In Progress"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_invalid_status_value_returns_422(self, client, db_session, users):
        ticket = _create_ticket(db_session, users)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Not A Status"},
        )

        assert response.status_code == 422

    def test_missing_status_returns_422(self, client, db_session, users):
        ticket = _create_ticket(db_session, users)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={},
        )

        assert response.status_code == 422
