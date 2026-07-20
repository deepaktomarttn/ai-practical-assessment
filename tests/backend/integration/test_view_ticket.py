"""Integration tests for GET /api/v1/tickets/{id} (view ticket)."""

from app.models import Comment, Ticket, TicketPriority, TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from helpers import create_ticket_via_api


class TestViewTicket:
    def test_get_ticket_returns_200_with_detail_payload(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, bob = users
        ticket = Ticket(
            title="Detail ticket",
            description="Full details here",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            created_by_id=alice.id,
            assigned_to_id=bob.id,
        )
        db_session.add(ticket)
        db_session.commit()

        response = client.get(f"/api/v1/tickets/{ticket.id}")

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == ticket.id
        assert body["title"] == "Detail ticket"
        assert body["description"] == "Full details here"
        assert body["priority"] == "Medium"
        assert body["status"] == "Open"
        assert body["assignee"]["id"] == bob.id
        assert body["createdBy"]["id"] == alice.id
        assert body["comments"] == []

    def test_get_ticket_includes_comments(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        alice, bob = users
        created = create_ticket_via_api(client, alice, title="Ticket with comments")
        db_session.add(
            Comment(
                ticket_id=created["id"],
                message="First comment",
                created_by_id=bob.id,
            )
        )
        db_session.commit()

        response = client.get(f"/api/v1/tickets/{created['id']}")

        assert response.status_code == 200
        comments = response.json()["comments"]
        assert len(comments) == 1
        assert comments[0]["message"] == "First comment"
        assert comments[0]["createdBy"]["id"] == bob.id

    def test_get_ticket_not_found_returns_404(self, client: TestClient):
        response = client.get("/api/v1/tickets/999")

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}
