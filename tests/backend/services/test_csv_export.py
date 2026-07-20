"""Unit tests for TicketService.export_csv.

Validates CSV structure, creator scoping, datetime formatting, and that export
does not run when the requesting user does not exist.
"""

import csv
import io
from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models import TicketPriority, TicketStatus
from app.services.ticket_service import TicketService
from factories import UTC_NOW, make_ticket


class TestCsvExport:
    def test_export_csv_includes_headers_and_creator_tickets(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_user_service: MagicMock,
        alice,
        bob,
    ):
        tickets = [
            make_ticket(
                ticket_id=1,
                title="Alice ticket",
                description="Created by Alice",
                priority=TicketPriority.HIGH,
                status=TicketStatus.OPEN,
                creator=alice,
                assignee=bob,
            ),
            make_ticket(
                ticket_id=2,
                title="Another Alice ticket",
                description="Also Alice",
                priority=TicketPriority.LOW,
                status=TicketStatus.IN_PROGRESS,
                creator=alice,
            ),
        ]
        mock_ticket_repo.list_by_created_by.return_value = tickets

        csv_content = ticket_service.export_csv(alice.id)
        rows = list(csv.DictReader(io.StringIO(csv_content)))

        mock_user_service.require_user.assert_called_once_with(alice.id)
        mock_ticket_repo.list_by_created_by.assert_called_once_with(alice.id)
        assert rows[0].keys() == {
            "Ticket ID",
            "Title",
            "Priority",
            "Status",
            "Assigned User",
            "Created Date",
            "Updated Date",
        }
        assert len(rows) == 2
        assert rows[0]["Ticket ID"] == "1"
        assert rows[0]["Title"] == "Alice ticket"
        assert rows[0]["Priority"] == "High"
        assert rows[0]["Status"] == "Open"
        assert rows[0]["Assigned User"] == "Bob Admin"
        assert rows[0]["Created Date"].endswith("Z")
        assert rows[0]["Updated Date"].endswith("Z")

    def test_export_csv_empty_result_returns_header_only(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        alice,
    ):
        mock_ticket_repo.list_by_created_by.return_value = []

        csv_content = ticket_service.export_csv(alice.id)
        rows = list(csv.DictReader(io.StringIO(csv_content)))

        assert rows == []

    def test_export_csv_unassigned_ticket_has_empty_assignee_column(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        alice,
    ):
        mock_ticket_repo.list_by_created_by.return_value = [
            make_ticket(
                ticket_id=5,
                title="No assignee",
                description="Unassigned",
                priority=TicketPriority.MEDIUM,
                status=TicketStatus.OPEN,
                creator=alice,
                assignee=None,
            ),
        ]

        csv_content = ticket_service.export_csv(alice.id)
        rows = list(csv.DictReader(io.StringIO(csv_content)))

        assert rows[0]["Assigned User"] == ""

    def test_export_csv_rejects_unknown_user(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
    ):
        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            ticket_service.export_csv(999)

        mock_ticket_repo.list_by_created_by.assert_not_called()

    def test_export_csv_formats_naive_datetime_as_utc(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        alice,
    ):
        ticket = make_ticket(
            ticket_id=7,
            title="Timestamp test",
            description="Check Z suffix",
            priority=TicketPriority.LOW,
            status=TicketStatus.OPEN,
            creator=alice,
        )
        ticket.created_at = UTC_NOW.replace(tzinfo=None)
        ticket.updated_at = UTC_NOW.replace(tzinfo=None)
        mock_ticket_repo.list_by_created_by.return_value = [ticket]

        csv_content = ticket_service.export_csv(alice.id)
        rows = list(csv.DictReader(io.StringIO(csv_content)))

        assert rows[0]["Created Date"] == "2026-07-20T12:00:00Z"
        assert rows[0]["Updated Date"] == "2026-07-20T12:00:00Z"
