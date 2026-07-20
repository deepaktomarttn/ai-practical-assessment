"""Integration tests for PATCH /api/v1/tickets/{id}/status."""

import pytest
from app.models import Ticket, TicketPriority, TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


def _create_ticket(
    db_session: Session,
    user,
    *,
    status: TicketStatus = TicketStatus.OPEN,
) -> Ticket:
    ticket = Ticket(
        title="Status workflow ticket",
        description="Testing transitions",
        priority=TicketPriority.MEDIUM,
        status=status,
        created_by_id=user.id,
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)
    return ticket


class TestChangeTicketStatus:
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
    def test_allowed_transitions_return_200_and_persist(
        self,
        client: TestClient,
        db_session: Session,
        users,
        initial_status: TicketStatus,
        target_status: str,
    ):
        alice = users[0]
        ticket = _create_ticket(db_session, alice, status=initial_status)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": target_status},
        )

        assert response.status_code == 200
        assert response.json()["status"] == target_status

        db_session.refresh(ticket)
        assert ticket.status.value == target_status

    def test_full_happy_path_lifecycle(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        ticket = _create_ticket(db_session, users[0])

        for target in ("In Progress", "Resolved", "Closed"):
            response = client.patch(
                f"/api/v1/tickets/{ticket.id}/status",
                json={"status": target},
            )
            assert response.status_code == 200
            assert response.json()["status"] == target

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.CLOSED

    def test_invalid_transition_returns_409_and_leaves_status_unchanged(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        ticket = _create_ticket(db_session, users[0], status=TicketStatus.OPEN)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Resolved"},
        )

        assert response.status_code == 409
        assert response.json() == {
            "detail": "Invalid status transition from 'Open' to 'Resolved'."
        }

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.OPEN

    def test_terminal_status_returns_409(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        ticket = _create_ticket(db_session, users[0], status=TicketStatus.CLOSED)

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Open"},
        )

        assert response.status_code == 409
        assert response.json() == {
            "detail": "Invalid status transition from 'Closed' to 'Open'."
        }

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.CLOSED

    def test_ticket_not_found_returns_404(self, client: TestClient):
        response = client.patch(
            "/api/v1/tickets/999/status",
            json={"status": "In Progress"},
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "Ticket with id 999 not found"}

    def test_invalid_status_value_returns_422(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        ticket = _create_ticket(db_session, users[0])

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={"status": "Not A Status"},
        )

        assert response.status_code == 422

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.OPEN

    def test_missing_status_returns_422(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
        ticket = _create_ticket(db_session, users[0])

        response = client.patch(
            f"/api/v1/tickets/{ticket.id}/status",
            json={},
        )

        assert response.status_code == 422

        db_session.refresh(ticket)
        assert ticket.status == TicketStatus.OPEN
