"""Integration tests for GET /api/v1/tickets (list)."""

from app.models import Ticket, TicketPriority, TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


class TestListTickets:
    def test_list_tickets_returns_200_with_summary_shape(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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
        assert body[0]["createdBy"]["id"] == alice.id
        assert "description" not in body[0]
        assert "createdAt" in body[0]
        assert "updatedAt" in body[0]

    def test_list_tickets_returns_empty_array_when_no_tickets(self, client: TestClient):
        response = client.get("/api/v1/tickets")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_tickets_includes_all_persisted_tickets(
        self,
        client: TestClient,
        sample_tickets,
    ):
        response = client.get("/api/v1/tickets")

        assert response.status_code == 200
        assert len(response.json()) == len(sample_tickets)
