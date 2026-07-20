"""Tests for the centralized ticket status state machine."""

import pytest

from app.exceptions import ConflictError
from app.models.enums import TicketStatus
from app.services.status_machine import (
    assert_valid_status_transition,
    get_allowed_target_statuses,
    is_valid_transition,
)


class TestStatusMachine:
    @pytest.mark.parametrize(
        ("current", "target"),
        [
            (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
            (TicketStatus.OPEN, TicketStatus.CANCELLED),
            (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
            (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED),
            (TicketStatus.RESOLVED, TicketStatus.CLOSED),
        ],
    )
    def test_allowed_transitions(self, current, target):
        assert is_valid_transition(current, target) is True
        assert_valid_status_transition(current, target)

    @pytest.mark.parametrize(
        ("current", "target"),
        [
            (TicketStatus.OPEN, TicketStatus.RESOLVED),
            (TicketStatus.OPEN, TicketStatus.CLOSED),
            (TicketStatus.IN_PROGRESS, TicketStatus.OPEN),
            (TicketStatus.IN_PROGRESS, TicketStatus.CLOSED),
            (TicketStatus.RESOLVED, TicketStatus.OPEN),
            (TicketStatus.RESOLVED, TicketStatus.CANCELLED),
            (TicketStatus.CLOSED, TicketStatus.OPEN),
            (TicketStatus.CANCELLED, TicketStatus.IN_PROGRESS),
        ],
    )
    def test_disallowed_transitions_raise_conflict(self, current, target):
        assert is_valid_transition(current, target) is False
        with pytest.raises(
            ConflictError,
            match=f"Invalid status transition from '{current.value}' to '{target.value}'.",
        ):
            assert_valid_status_transition(current, target)

    def test_get_allowed_target_statuses_for_open(self):
        assert get_allowed_target_statuses(TicketStatus.OPEN) == frozenset(
            {TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}
        )

    def test_get_allowed_target_statuses_for_terminal_states(self):
        assert get_allowed_target_statuses(TicketStatus.CLOSED) == frozenset()
        assert get_allowed_target_statuses(TicketStatus.CANCELLED) == frozenset()
