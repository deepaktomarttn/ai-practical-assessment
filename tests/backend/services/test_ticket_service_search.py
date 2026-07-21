"""Unit tests for TicketService.search_tickets and list_tickets.

Verifies that query parameters are translated into repository search criteria
and that ORM rows are mapped to summary responses.
"""
from datetime import date
from unittest.mock import MagicMock

import pytest

from app.models import TicketPriority, TicketStatus
from app.repositories import TicketSearchCriteria
from app.schemas import TicketListQueryParams
from app.services.ticket_service import TicketService
from factories import make_ticket


class TestTicketSearch:
    def test_search_tickets_maps_results_to_summaries(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        alice,
        bob,
    ):
        tickets = [
            make_ticket(
                ticket_id=1,
                title="Login page error",
                description="Users cannot log in",
                priority=TicketPriority.HIGH,
                status=TicketStatus.OPEN,
                creator=alice,
                assignee=bob,
            ),
            make_ticket(
                ticket_id=2,
                title="Printer offline",
                description="Office printer down",
                priority=TicketPriority.LOW,
                status=TicketStatus.CLOSED,
                creator=bob,
            ),
        ]
        mock_ticket_repo.list_with_summary.return_value = tickets

        results = ticket_service.search_tickets(
            TicketListQueryParams(
                title="login",
                status=TicketStatus.OPEN,
                priority=TicketPriority.HIGH,
                assigned_to_id=bob.id,
                created_by_id=alice.id,
                sort="updatedAt",
                order="asc",
            )
        )

        criteria: TicketSearchCriteria = mock_ticket_repo.list_with_summary.call_args.args[0]
        assert criteria.title == "login"
        assert criteria.status == TicketStatus.OPEN
        assert criteria.priority == TicketPriority.HIGH
        assert criteria.assigned_to_id == bob.id
        assert criteria.created_by_id == alice.id
        assert criteria.sort_by == "updated_at"
        assert criteria.sort_order == "asc"
        assert len(results) == 2
        assert results[0].title == "Login page error"
        assert results[0].assignee.name == "Bob Admin"
        assert results[1].status == TicketStatus.CLOSED

    def test_search_tickets_maps_created_date_range(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
    ):
        mock_ticket_repo.list_with_summary.return_value = []

        ticket_service.search_tickets(
            TicketListQueryParams(
                createdFrom="2026-03-01",
                createdTo="2026-07-20",
            )
        )

        criteria: TicketSearchCriteria = mock_ticket_repo.list_with_summary.call_args.args[0]
        assert criteria.created_from == date(2026, 3, 1)
        assert criteria.created_to == date(2026, 7, 20)

    def test_list_tickets_delegates_to_search_tickets(
        self,
        ticket_service: TicketService,
        monkeypatch: pytest.MonkeyPatch,
    ):
        captured: list[TicketListQueryParams] = []

        def fake_search(params: TicketListQueryParams):
            captured.append(params)
            return []

        monkeypatch.setattr(ticket_service, "search_tickets", fake_search)

        ticket_service.list_tickets(
            q="printer",
            unassigned=True,
            sort="priority",
            order="desc",
        )

        assert len(captured) == 1
        params = captured[0]
        assert params.q == "printer"
        assert params.unassigned is True
        assert params.sort == "priority"
        assert params.order == "desc"

    def test_search_tickets_unassigned_filter(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        alice,
    ):
        unassigned_ticket = make_ticket(
            ticket_id=3,
            title="Unassigned ticket",
            description="No owner",
            priority=TicketPriority.MEDIUM,
            status=TicketStatus.OPEN,
            creator=alice,
            assignee=None,
        )
        mock_ticket_repo.list_with_summary.return_value = [unassigned_ticket]

        results = ticket_service.search_tickets(
            TicketListQueryParams(unassigned=True),
        )

        criteria = mock_ticket_repo.list_with_summary.call_args.args[0]
        assert criteria.unassigned is True
        assert criteria.assigned_to_id is None
        assert len(results) == 1
        assert results[0].assignee is None
