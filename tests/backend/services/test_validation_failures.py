"""Unit tests for validation failures at the service and schema boundary.

Pydantic request validation is tested here when it guards service inputs.
Service tests assert that invalid references never reach the repository layer.
"""

from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from app.exceptions import NotFoundError
from app.models import TicketPriority
from app.schemas import (
    CommentCreateRequest,
    TicketCreateRequest,
    TicketListQueryParams,
    TicketUpdateRequest,
)
from app.services import CommentService, TicketService


class TestSchemaValidationFailures:
    def test_ticket_create_rejects_empty_title(self):
        with pytest.raises(ValidationError):
            TicketCreateRequest(
                title="   ",
                description="Details",
                priority=TicketPriority.LOW,
            )

    def test_ticket_create_rejects_empty_description(self):
        with pytest.raises(ValidationError):
            TicketCreateRequest(
                title="Valid title",
                description="",
                priority=TicketPriority.LOW,
            )

    def test_ticket_update_requires_at_least_one_field(self):
        with pytest.raises(ValidationError, match="At least one field must be provided"):
            TicketUpdateRequest()

    def test_ticket_update_rejects_whitespace_only_title(self):
        with pytest.raises(ValidationError):
            TicketUpdateRequest(title="   ")

    def test_comment_create_rejects_empty_message(self):
        with pytest.raises(ValidationError):
            CommentCreateRequest(message="   ")

    def test_search_params_reject_conflicting_assignee_filters(self):
        with pytest.raises(
            ValidationError,
            match="unassigned and assignedToId cannot be used together",
        ):
            TicketListQueryParams(unassigned=True, assignedToId=1)

    def test_search_params_reject_invalid_created_date_range(self):
        with pytest.raises(
            ValidationError,
            match="createdTo must be on or after createdFrom",
        ):
            TicketListQueryParams(createdFrom="2026-07-20", createdTo="2026-07-01")

    def test_search_params_strip_blank_title_to_none(self):
        params = TicketListQueryParams(title="   ")
        assert params.title is None


class TestServiceValidationFailures:
    def test_get_ticket_not_found(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
    ):
        mock_ticket_repo.get_by_id_with_details.return_value = None

        with pytest.raises(NotFoundError, match="Ticket with id 404 not found"):
            ticket_service.get_ticket(404)

    def test_create_ticket_unknown_creator_skips_persistence(
        self,
        ticket_service: TicketService,
        mock_ticket_repo: MagicMock,
        mock_db: MagicMock,
    ):
        with pytest.raises(NotFoundError):
            ticket_service.create_ticket(
                999,
                TicketCreateRequest(
                    title="No creator",
                    description="Fails early",
                    priority=TicketPriority.MEDIUM,
                ),
            )

        mock_ticket_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()

    def test_add_comment_unknown_author_skips_persistence(
        self,
        comment_service: CommentService,
        mock_ticket_repo: MagicMock,
        mock_comment_repo: MagicMock,
        mock_db: MagicMock,
        open_ticket,
    ):
        mock_ticket_repo.exists.return_value = True

        with pytest.raises(NotFoundError, match="User with id 999 not found"):
            comment_service.add_comment(
                open_ticket.id,
                999,
                CommentCreateRequest(message="No author"),
            )

        mock_comment_repo.add.assert_not_called()
        mock_db.commit.assert_not_called()
