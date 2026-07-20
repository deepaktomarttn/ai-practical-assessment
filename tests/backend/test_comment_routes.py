"""Tests for comment API routes."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import Comment, Ticket, TicketPriority, TicketStatus, User, UserRole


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
def sample_ticket(db_session, users):
    alice, bob = users
    ticket = Ticket(
        title="Login issue",
        description="Cannot sign in",
        priority=TicketPriority.HIGH,
        status=TicketStatus.OPEN,
        created_by_id=alice.id,
        assigned_to_id=bob.id,
    )
    db_session.add(ticket)
    db_session.commit()
    return ticket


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


class TestListComments:
    def test_list_comments_returns_200(self, client, db_session, sample_ticket, users):
        alice, bob = users
        db_session.add(
            Comment(
                ticket_id=sample_ticket.id,
                message="First comment",
                created_by_id=bob.id,
            )
        )
        db_session.commit()

        response = client.get(f"/api/v1/tickets/{sample_ticket.id}/comments")

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["message"] == "First comment"
        assert body[0]["ticketId"] == sample_ticket.id
        assert body[0]["createdBy"]["id"] == bob.id
        assert "createdAt" in body[0]

    def test_list_comments_returns_empty_array(self, client, sample_ticket):
        response = client.get(f"/api/v1/tickets/{sample_ticket.id}/comments")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_comments_ticket_not_found_returns_404(self, client):
        response = client.get("/api/v1/tickets/999/comments")

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}


class TestAddComment:
    def test_add_comment_returns_201(self, client, sample_ticket, users):
        _, bob = users
        response = client.post(
            f"/api/v1/tickets/{sample_ticket.id}/comments",
            headers={"X-User-Id": str(bob.id)},
            json={"message": "Investigating the issue now."},
        )

        assert response.status_code == 201
        body = response.json()
        assert body["message"] == "Investigating the issue now."
        assert body["ticketId"] == sample_ticket.id
        assert body["createdBy"]["id"] == bob.id
        assert body["createdBy"]["name"] == "Bob Admin"

    def test_add_comment_missing_header_returns_400(self, client, sample_ticket):
        response = client.post(
            f"/api/v1/tickets/{sample_ticket.id}/comments",
            json={"message": "No header"},
        )

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}

    def test_add_comment_ticket_not_found_returns_404(self, client, users):
        _, bob = users
        response = client.post(
            "/api/v1/tickets/999/comments",
            headers={"X-User-Id": str(bob.id)},
            json={"message": "Orphan comment"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_add_comment_user_not_found_returns_404(self, client, sample_ticket):
        response = client.post(
            f"/api/v1/tickets/{sample_ticket.id}/comments",
            headers={"X-User-Id": "999"},
            json={"message": "Unknown author"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

    def test_add_comment_rejects_empty_message(self, client, sample_ticket, users):
        _, bob = users
        response = client.post(
            f"/api/v1/tickets/{sample_ticket.id}/comments",
            headers={"X-User-Id": str(bob.id)},
            json={"message": "   "},
        )

        assert response.status_code == 422

    def test_add_comment_rejects_missing_message(self, client, sample_ticket, users):
        _, bob = users
        response = client.post(
            f"/api/v1/tickets/{sample_ticket.id}/comments",
            headers={"X-User-Id": str(bob.id)},
            json={},
        )

        assert response.status_code == 422
