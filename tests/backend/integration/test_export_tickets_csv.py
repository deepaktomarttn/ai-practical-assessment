"""Integration tests for GET /api/v1/tickets/export (CSV)."""

import csv
import io

from app.models import Ticket, TicketPriority, TicketStatus
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from helpers import create_ticket_via_api, user_header


class TestExportTicketsCsv:
    def test_export_returns_csv_with_headers_and_creator_scoped_rows(
        self,
        client: TestClient,
        users,
    ):
        alice, bob = users
        create_ticket_via_api(
            client,
            alice,
            title="Alice ticket",
            description="Created by Alice",
            priority="High",
            assigned_to_id=bob.id,
        )
        create_ticket_via_api(
            client,
            bob,
            title="Bob ticket",
            description="Created by Bob",
            priority="Low",
        )

        response = client.get(
            "/api/v1/tickets/export",
            headers=user_header(alice),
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

    def test_export_returns_header_only_when_no_tickets(self, client: TestClient, users):
        alice, _ = users

        response = client.get(
            "/api/v1/tickets/export",
            headers=user_header(alice),
        )

        assert response.status_code == 200
        rows = list(csv.DictReader(io.StringIO(response.text)))
        assert rows == []
        assert "Ticket ID,Title,Priority,Status,Assigned User,Created Date,Updated Date" in response.text

    def test_export_missing_header_returns_400(self, client: TestClient):
        response = client.get("/api/v1/tickets/export")

        assert response.status_code == 400
        assert response.json() == {"detail": "X-User-Id header is required"}

    def test_export_unknown_user_returns_404(self, client: TestClient):
        response = client.get(
            "/api/v1/tickets/export",
            headers=user_header(999),
        )

        assert response.status_code == 404
        assert response.json() == {"detail": "User with id 999 not found"}

    def test_export_route_not_treated_as_ticket_id(self, client: TestClient, users):
        alice, _ = users

        response = client.get(
            "/api/v1/tickets/export",
            headers=user_header(alice),
        )

        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/csv")

    def test_export_unassigned_ticket_has_empty_assignee_column(
        self,
        client: TestClient,
        db_session: Session,
        users,
    ):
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
            headers=user_header(alice),
        )

        assert response.status_code == 200
        rows = list(csv.DictReader(io.StringIO(response.text)))
        assert len(rows) == 1
        assert rows[0]["Assigned User"] == ""
