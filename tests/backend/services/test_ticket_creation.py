"""Unit tests for TicketService.create_ticket.

Verifies default status, creator resolution, optional assignee handling,
and that persistence is only invoked after user validation succeeds.
"""

from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models import Ticket, TicketPriority, TicketStatus
from app.schemas import TicketCreateRequest
from app.services.ticket_service import TicketService


class TestTicketCreation:
    def test_create_ticket_sets_open_status_and_persists(
        self,
        ticket_service: TicketService,
        mock_db: MagicMock,
        mock_ticket_repo: MagicMock,
        mock_user_service: MagicMock,
        alice,
        bob,
        open_ticket,
    ):
        mock_ticket_repo.add.side_effect = lambda ticket: _assign_id(ticket, open_ticket)
        mock_ticket_repo.get_by_id_with_details.return_value = open_ticket

        result = ticket_service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Login issue",
                description="Cannot log in",
                priority=TicketPriority.HIGH,
                assigned_to_id=bob.id,
            ),
        )

        mock_user_service.require_user.assert_any_call(alice.id)
        mock_user_service.require_user.assert_any_call(bob.id)
        mock_ticket_repo.add.assert_called_once()
        saved_ticket: Ticket = mock_ticket_repo.add.call_args.args[0]
        assert saved_ticket.title == "Login issue"
        assert saved_ticket.description == "Cannot log in"
        assert saved_ticket.priority == TicketPriority.HIGH
        assert saved_ticket.status == TicketStatus.OPEN
        assert saved_ticket.created_by_id == alice.id
        assert saved_ticket.assigned_to_id == bob.id
        mock_db.commit.assert_called_once()
        assert result.id == open_ticket.id
        assert result.status == TicketStatus.OPEN
        assert result.assignee.id == bob.id
        assert result.created_by.id == alice.id

    def test_create_ticket_without_assignee_skips_assignee_lookup(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_user_service: MagicMock,
        alice,
        open_ticket,
    ):
        unassigned = open_ticket
        unassigned.assigned_to_id = None
        unassigned.assignee = None
        mock_ticket_repo.add.side_effect = lambda ticket: _assign_id(ticket, unassigned)
        mock_ticket_repo.get_by_id_with_details.return_value = unassigned

        ticket_service.create_ticket(
            alice.id,
            TicketCreateRequest(
                title="Printer offline",
                description="No assignee",
                priority=TicketPriority.LOW,
            ),
        )

        mock_user_service.require_user.assert_called_once_with(alice.id)
        saved_ticket: Ticket = mock_ticket_repo.add.call_args.args[0]
        assert saved_ticket.assigned_to_id is None

    def test_create_ticket_rejects_unknown_creator(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
    ):
        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            ticket_service.create_ticket(
                999,
                TicketCreateRequest(
                    title="Orphan ticket",
                    description="No creator",
                    priority=TicketPriority.MEDIUM,
                ),
            )

        mock_ticket_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()

    def test_create_ticket_rejects_unknown_assignee(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
        alice,
    ):
        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            ticket_service.create_ticket(
                alice.id,
                TicketCreateRequest(
                    title="Bad assignee",
                    description="Unknown user",
                    priority=TicketPriority.HIGH,
                    assigned_to_id=999,
                ),
            )

        mock_ticket_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()


def _assign_id(source: Ticket, template: Ticket) -> Ticket:
    source.id = template.id
    source.created_at = template.created_at
    source.updated_at = template.updated_at
    source.creator = template.creator
    source.assignee = template.assignee
    source.comments = template.comments
    return source
