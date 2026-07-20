"""Tests for ticket API routes."""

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
    bob = User(name="Bob Admin", email="bob@example.com", role=UserRole.ADMIN)
    session.add_all([alice, bob])
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def users(db_session):
    alice = db_session.scalar(select(User).where(User.email == "alice@example.com"))
    bob = db_session.scalar(select(User).where(User.email == "bob@example.com"))
    return alice, bob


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


class TestCreateTicket:
    def test_create_ticket_returns_201(self, client, users):
        alice, bob = users
        response = client.post(
            "/api/v1/tickets",
            headers={"X-User-Id": str(alice.id)},
            json={
                "title": "Login page not loading",
                "description": "Users report a blank page.",
                "priority": "High",
                "assignedToId": bob.id,
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["title"] == "Login page not loading"
        assert body["status"] == "Open"
        assert body["priority"] == "High"
        assert body["assignee"]["id"] == bob.id
        assert body["createdBy"]["id"] == alice.id
        assert body["comments"] == []
        assert "createdAt" in body
        assert "updatedAt" in body

    def test_create_ticket_missing_header_returns_400(self, client):
        response = client.post(
            "/api/v1/tickets",
            json={
                "title": "No header",
                "description": "Missing user header",
                "priority": "Low",
            },
        )

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}

    def test_create_ticket_unknown_user_returns_404(self, client):
        response = client.post(
            "/api/v1/tickets",
            headers={"X-User-Id": "999"},
            json={
                "title": "Unknown creator",
                "description": "Should fail",
                "priority": "Low",
            },
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

    def test_create_ticket_unknown_assignee_returns_404(self, client, users):
        alice, _ = users
        response = client.post(
            "/api/v1/tickets",
            headers={"X-User-Id": str(alice.id)},
            json={
                "title": "Bad assignee",
                "description": "Should fail",
                "priority": "Medium",
                "assignedToId": 999,
            },
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

    def test_create_ticket_rejects_status_field(self, client, users):
        alice, _ = users
        response = client.post(
            "/api/v1/tickets",
            headers={"X-User-Id": str(alice.id)},
            json={
                "title": "Invalid body",
                "description": "Has status field",
                "priority": "Low",
                "status": "Closed",
            },
        )

        assert response.status_code == 422

    def test_create_ticket_rejects_empty_title(self, client, users):
        alice, _ = users
        response = client.post(
            "/api/v1/tickets",
            headers={"X-User-Id": str(alice.id)},
            json={
                "title": "   ",
                "description": "Valid description",
                "priority": "Low",
            },
        )

        assert response.status_code == 422


class TestListTickets:
    def test_list_tickets_returns_200(self, client, db_session, users):
        alice, bob = users
        ticket = Ticket(
            title="Printer offline",
            description="Office printer down",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get("/api/v1/tickets")

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["title"] == "Printer offline"
        assert body[0]["assignee"]["name"] == "Bob Admin"
        assert "description" not in body[0]

    def test_list_tickets_search_by_keyword(self, client, db_session, users):
        alice, _ = users
        db_session.add_all(
            [
                Ticket(
                    title="Login issue",
                    description="Cannot sign in",
                    priority=TicketPriority.HIGH,
                    status=TicketStatus.OPEN,
                    created_by_id=alice.id,
                ),
                Ticket(
                    title="Printer offline",
                    description="Paper jam",
                    priority=TicketPriority.LOW,
                    status=TicketStatus.OPEN,
                    created_by_id=alice.id,
                ),
            ]
        )
        db_session.commit()

        response = client.get("/api/v1/tickets", params={"q": "login"})

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Login issue"

    def test_list_tickets_rejects_conflicting_filters(self, client):
        response = client.get(
            "/api/v1/tickets",
            params={"unassigned": True, "assignedToId": 1},
        )

        assert response.status_code == 422

    def test_list_tickets_invalid_sort_returns_422(self, client):
        response = client.get("/api/v1/tickets", params={"sort": "invalid"})

        assert response.status_code == 422

    def test_list_tickets_filter_by_title(self, client, db_session, users):
        alice, _ = users
        db_session.add_all(
            [
                Ticket(
                    title="Login issue",
                    description="Cannot sign in",
                    priority=TicketPriority.HIGH,
                    status=TicketStatus.OPEN,
                    created_by_id=alice.id,
                ),
                Ticket(
                    title="Printer offline",
                    description="Login error on printer UI",
                    priority=TicketPriority.LOW,
                    status=TicketStatus.OPEN,
                    created_by_id=alice.id,
                ),
            ]
        )
        db_session.commit()

        response = client.get("/api/v1/tickets", params={"title": "login"})

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Login issue"

    def test_list_tickets_combined_filters(self, client, db_session, users):
        alice, bob = users
        db_session.add_all(
            [
                Ticket(
                    title="Login issue",
                    description="Cannot sign in",
                    priority=TicketPriority.HIGH,
                    status=TicketStatus.OPEN,
                    created_by_id=alice.id,
                    assigned_to_id=bob.id,
                ),
                Ticket(
                    title="Login timeout",
                    description="Session expires",
                    priority=TicketPriority.HIGH,
                    status=TicketStatus.CLOSED,
                    created_by_id=alice.id,
                    assigned_to_id=bob.id,
                ),
            ]
        )
        db_session.commit()

        response = client.get(
            "/api/v1/tickets",
            params={
                "title": "login",
                "priority": "High",
                "status": "Open",
                "assignedToId": bob.id,
                "createdById": alice.id,
            },
        )

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["title"] == "Login issue"


class TestGetTicket:
    def test_get_ticket_returns_200(self, client, db_session, users):
        alice, _ = users
        ticket = Ticket(
            title="Detail ticket",
            description="Full details here",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(f"/api/v1/tickets/{ticket.id}")

        assert response.status_code == 200
        body = response.json()
        assert body["description"] == "Full details here"
        assert body["comments"] == []

    def test_get_ticket_not_found_returns_404(self, client):
        response = client.get("/api/v1/tickets/999")

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}


class TestUpdateTicket:
    def test_update_ticket_returns_200(self, client, db_session, users):
        alice, bob = users
        ticket = Ticket(
            title="Original",
            description="Original description",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}",
            json={
                "title": "Updated title",
                "priority": "Critical",
                "assignedToId": bob.id,
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "Updated title"
        assert body["priority"] == "Critical"
        assert body["assignee"]["id"] == bob.id

    def test_update_ticket_unassign(self, client, db_session, users):
        alice, bob = users
        ticket = Ticket(
            title="Assigned",
            description="Has assignee",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}",
            json={"assignedToId": None},
        )

        assert response.status_code == 200
        assert response.json()["assignee"] is None

    def test_update_ticket_not_found_returns_404(self, client):
        response = client.patch(
            "/api/v1/tickets/999",
            json={"title": "Missing ticket"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_update_ticket_rejects_empty_body(self, client, db_session, users):
        alice, _ = users
        ticket = Ticket(
            title="Ticket",
            description="Description",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.patch(f"/api/v1/tickets/{ticket.id}", json={})

        assert response.status_code == 422

    def test_update_ticket_rejects_status_field(self, client, db_session, users):
        alice, _ = users
        ticket = Ticket(
            title="Ticket",
            description="Description",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}",
            json={"status": "Closed"},
        )

        assert response.status_code == 422
