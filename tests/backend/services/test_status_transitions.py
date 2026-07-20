"""Unit tests for TicketService.update_status.

Exercises valid lifecycle transitions, invalid jumps, and terminal-state
guards using mocked persistence so only state-machine rules are under test.
"""

from unittest.mock import MagicMock

import pytest

from app.exceptions import ConflictError, NotFoundError
from app.models import TicketPriority, TicketStatus
from app.schemas import TicketStatusUpdateRequest
from app.services.ticket_service import TicketService
from factories import make_ticket


class TestStatusTransitions:
    @pytest.mark.parametrize(
        ("start_status", "target_status"),
        [
            (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
            (TicketStatus.OPEN, TicketStatus.CANCELLED),
            (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
            (TicketStatus.RESOLVED, TicketStatus.CLOSED),
        ],
    )
    def test_valid_transitions_update_status(
        self,
        ticket_service: TicketService,
        mock_db: MagicMock,
        mock_ticket_repo: MagicMock,
        alice,
        start_status: TicketStatus,
        target_status: TicketStatus,
    ):
        ticket = make_ticket(
            ticket_id=10,
            title="Lifecycle",
            description="Status flow",
            priority=TicketPriority.MEDIUM,
            status=start_status,
            creator=alice,
        )
        mock_ticket_repo.get_by_id_with_details.return_value = ticket

        result = ticket_service.update_status(
            ticket.id,
            TicketStatusUpdateRequest(status=target_status),
        )

        assert ticket.status == target_status
        mock_ticket_repo.touch_updated_at.assert_called_once_with(ticket)
        mock_db.commit.assert_called_once()
        assert result.status == target_status

    @pytest.mark.parametrize(
        ("start_status", "target_status"),
        [
            (TicketStatus.OPEN, TicketStatus.RESOLVED),
            (TicketStatus.OPEN, TicketStatus.CLOSED),
            (TicketStatus.IN_PROGRESS, TicketStatus.OPEN),
            (TicketStatus.RESOLVED, TicketStatus.OPEN),
            (TicketStatus.CLOSED, TicketStatus.OPEN),
            (TicketStatus.CANCELLED, TicketStatus.IN_PROGRESS),
        ],
    )
    def test_invalid_transitions_raise_conflict_without_persisting(
        self,
        ticket_service: TicketService,
        mock_db: MagicMock,
        mock_ticket_repo: MagicMock,
        alice,
        start_status: TicketStatus,
        target_status: TicketStatus,
    ):
        ticket = make_ticket(
            ticket_id=11,
            title="Invalid move",
            description="Should fail",
            priority=TicketPriority.HIGH,
            status=start_status,
            creator=alice,
        )
        mock_ticket_repo.get_by_id_with_details.return_value = ticket

        with pytest.raises(
            ConflictError,
            match=(
                f"Invalid status transition from '{start_status.value}' "
                f"to '{target_status.value}'."
            ),
        ):
            ticket_service.update_status(
                ticket.id,
                TicketStatusUpdateRequest(status=target_status),
            )

        assert ticket.status == start_status
        mock_ticket_repo.touch_updated_at.assert_not_called()
        mock_db.commit.assert_not_called()

    def test_update_status_ticket_not_found(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = None

        with pytest.raises(NotFoundError, match="Ticket with id 999 not found"):
            ticket_service.update_status(
                999,
                TicketStatusUpdateRequest(status=TicketStatus.IN_PROGRESS),
            )

        mock_db.commit.assert_not_called()
