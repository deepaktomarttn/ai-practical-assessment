"""Integration tests for PATCH /api/v1/tickets/{id} (update ticket)."""

from app.models import Ticket, TicketPriority, TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from helpers import get_ticket_from_db


class TestUpdateTicket:
    def test_update_ticket_returns_200_and_persists_changes(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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
                "description": "Updated description",
                "priority": "Critical",
                "assignedToId": bob.id,
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert body["title"] == "Updated title"
        assert body["description"] == "Updated description"
        assert body["priority"] == "Critical"
        assert body["assignee"]["id"] == bob.id

        db_session.refresh(ticket)
        assert ticket.title == "Updated title"
        assert ticket.description == "Updated description"
        assert ticket.priority == TicketPriority.CRITICAL
        assert ticket.assigned_to_id == bob.id

    def test_update_ticket_unassign_persists_null_assignee(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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

        db_session.refresh(ticket)
        assert ticket.assigned_to_id is None

    def test_update_ticket_not_found_returns_404(self, client: TestClient):
        response = client.patch(
            "/api/v1/tickets/999",
            json={"title": "Missing ticket"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_update_ticket_rejects_empty_body(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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

        persisted = get_ticket_from_db(db_session, ticket.id)
        assert persisted.title == "Ticket"

    def test_update_ticket_rejects_status_field(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.OPEN

    def test_update_ticket_unknown_assignee_returns_404(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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
            json={"assignedToId": 999},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

        db_session.refresh(ticket)
        assert ticket.assigned_to_id is None
