"""Tests for ticket CSV export API route."""

import csv
import io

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
from app.schemas import TicketCreateRequest
from app.services import TicketService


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


class TestExportTickets:
    def test_export_returns_csv_with_headers(self, client, db_session, users):
        alice, bob = users
        service = TicketService(db_session)
        service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Alice ticket",
                description="Created by Alice",
                priority=TicketPriority.HIGH,
                assigned_to_id=bob.id,
            ),
        )
        service.create_ticket(
            bob.id,
            TicketCreateRequest(
                title="Bob ticket",
                description="Created by Bob",
                priority=TicketPriority.LOW,
            ),
        )

        response = client.get(
            "/api/v1/tickets/export",
            headers={"X-User-Id": str(alice.id)},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/csv")
        assert response.headers["content-disposition"] == 'attachment; filename="tickets-export.csv"'

        rows = list(csv.DictReader(io.StringIO(response.text)))
        assert len(rows) == 1
        assert rows[0]["Title"] == "Alice ticket"
        assert rows[0]["Assigned User"] == "Bob Admin"
        assert rows[0]["Priority"] == "High"
        assert rows[0]["Status"] == "Open"
        assert rows[0]["Ticket ID"]
        assert rows[0]["Created Date"].endswith("Z")
        assert rows[0]["Updated Date"].endswith("Z")

    def test_export_returns_header_only_when_no_tickets(self, client, users):
        alice, _ = users
        response = client.get(
            "/api/v1/tickets/export",
            headers={"X-User-Id": str(alice.id)},
        )

        assert response.status_code == 200
        rows = list(csv.DictReader(io.StringIO(response.text)))
        assert rows == []
        assert "Ticket ID,Title,Priority,Status,Assigned User,Created Date,Updated Date" in response.text

    def test_export_missing_header_returns_400(self, client):
        response = client.get("/api/v1/tickets/export")

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}

    def test_export_unknown_user_returns_404(self, client):
        response = client.get(
            "/api/v1/tickets/export",
            headers={"X-User-Id": "999"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

    def test_export_route_not_treated_as_ticket_id(self, client, users):
        alice, _ = users
        response = client.get(
            "/api/v1/tickets/export",
            headers={"X-User-Id": str(alice.id)},
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/csv")

    def test_export_unassigned_ticket_has_empty_assignee(self, client, db_session, users):
        alice, _ = users
        ticket = Ticket(
            title="Unassigned ticket",
            description="No assignee",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(
            "/api/v1/tickets/export",
            headers={"X-User-Id": str(alice.id)},
        )

        rows = list(csv.DictReader(io.StringIO(response.text)))
        assert len(rows) == 1
        assert rows[0]["Assigned User"] == ""
