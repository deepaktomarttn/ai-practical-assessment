"""Integration tests for POST /api/v1/tickets."""

from app.models import TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from helpers import count_tickets, get_ticket_from_db, user_header


class TestCreateTicket:
    def test_create_ticket_returns_201_with_expected_payload(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, bob = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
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
        assert body["description"] == "Users report a blank page."
        assert body["status"] == "Open"
        assert body["priority"] == "High"
        assert body["assignee"]["id"] == bob.id
        assert body["createdBy"]["id"] == alice.id
        assert body["comments"] == []
        assert "createdAt" in body
        assert "updatedAt" in body

        ticket = get_ticket_from_db(db_session, body["id"])
        assert ticket is not None
        assert ticket.title == "Login page not loading"
        assert ticket.status == TicketStatus.OPEN
        assert ticket.created_by_id == alice.id
        assert ticket.assigned_to_id == bob.id

    def test_create_ticket_without_assignee_persists_unassigned(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, _ = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
            json={
                "title": "Printer offline",
                "description": "No assignee",
                "priority": "Low",
            },
        )

        assert response.status_code == 201
        body = response.json()
        assert body["assignee"] is None

        ticket = get_ticket_from_db(db_session, body["id"])
        assert ticket.assigned_to_id is None

    def test_create_ticket_missing_header_returns_400(self, client: TestClient, db_session: Session):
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
        assert count_tickets(db_session) == 0

    def test_create_ticket_unknown_user_returns_404(self, client: TestClient, db_session: Session):
        response = client.post(
            "/api/v1/tickets",
            headers=user_header(999),
            json={
                "title": "Unknown creator",
                "description": "Should fail",
                "priority": "Low",
            },
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}
        assert count_tickets(db_session) == 0

    def test_create_ticket_unknown_assignee_returns_404(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, _ = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
            json={
                "title": "Bad assignee",
                "description": "Should fail",
                "priority": "Medium",
                "assignedToId": 999,
            },
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}
        assert count_tickets(db_session) == 0

    def test_create_ticket_rejects_status_field(self, client: TestClient, users):
        alice, _ = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
            json={
                "title": "Invalid body",
                "description": "Has status field",
                "priority": "Low",
                "status": "Closed",
            },
        )

        assert response.status_code == 422

    def test_create_ticket_rejects_empty_title(self, client: TestClient, users, db_session: Session):
        alice, _ = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
            json={
                "title": "   ",
                "description": "Valid description",
                "priority": "Low",
            },
        )

        assert response.status_code == 422
        assert count_tickets(db_session) == 0

    def test_create_ticket_rejects_missing_description(self, client: TestClient, users):
        alice, _ = users

        response = client.post(
            "/api/v1/tickets",
            headers=user_header(alice),
            json={"title": "Missing description", "priority": "Low"},
        )

        assert response.status_code == 422
