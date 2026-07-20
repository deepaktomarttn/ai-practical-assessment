"""Unit tests for TicketService.update_ticket.

Covers field updates, assignee changes, explicit unassignment, and
not-found handling without writing to a real database.
"""

from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models import TicketPriority
from app.schemas import TicketUpdateRequest
from app.services.ticket_service import TicketService


class TestTicketUpdates:
    def test_update_ticket_changes_requested_fields(
        self,
        ticket_service: TicketService,
        mock_db: MagicMock,
        mock_ticket_repo: MagicMock,
        mock_user_service: MagicMock,
        open_ticket,
        bob,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = open_ticket

        result = ticket_service.update_ticket(
            open_ticket.id,
            TicketUpdateRequest(
                title="Updated title",
                description="Updated description",
                priority=TicketPriority.CRITICAL,
                assigned_to_id=bob.id,
            ),
        )

        assert open_ticket.title == "Updated title"
        assert open_ticket.description == "Updated description"
        assert open_ticket.priority == TicketPriority.CRITICAL
        assert open_ticket.assigned_to_id == bob.id
        mock_user_service.require_user.assert_called_once_with(bob.id)
        mock_ticket_repo.touch_updated_at.assert_called_once_with(open_ticket)
        mock_db.commit.assert_called_once()
        assert result.title == "Updated title"

    def test_update_ticket_partial_update_leaves_other_fields(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        open_ticket,
    ):
        original_description = open_ticket.description
        mock_ticket_repo.get_by_id_with_details.return_value = open_ticket

        ticket_service.update_ticket(
            open_ticket.id,
            TicketUpdateRequest(title="Only title"),
        )

        assert open_ticket.title == "Only title"
        assert open_ticket.description == original_description

    def test_update_ticket_unassign_clears_assignee(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        open_ticket,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = open_ticket

        ticket_service.update_ticket(
            open_ticket.id,
            TicketUpdateRequest(assigned_to_id=None),
        )

        assert open_ticket.assigned_to_id is None

    def test_update_ticket_rejects_unknown_assignee(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
        open_ticket,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = open_ticket

        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            ticket_service.update_ticket(
                open_ticket.id,
                TicketUpdateRequest(assigned_to_id=999),
            )

        mock_db.commit.assert_not_called()

    def test_update_ticket_not_found(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = None

        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            ticket_service.update_ticket(999, TicketUpdateRequest(title="Missing"))

        mock_ticket_repo.touch_updated_at.assert_not_called()
        mock_db.commit.assert_not_called()
