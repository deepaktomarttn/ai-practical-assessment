"""Optional integration test: ticket tools via MCP stdio (ASSISTANT_USE_MCP=true)."""

import os

import pytest
from sqlalchemy.orm import Session

from app.assistant.tools.gateway import build_ticket_gateway
from app.models.ticket import Ticket


@pytest.mark.skipif(
    os.environ.get("ASSISTANT_USE_MCP", "").lower() not in ("1", "true", "yes"),
    reason="Set ASSISTANT_USE_MCP=true to exercise the MCP ticket gateway",
)
def test_mcp_get_ticket_details(
    db_session: Session,
    seed_users: list,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ASSISTANT_USE_MCP", "true")
    monkeypatch.setenv("ASSISTANT_MCP_PERSISTENT", "false")
    from app.assistant.tools import mcp_session
    from app.core.config import get_settings

    get_settings.cache_clear()
    mcp_session.stop_persistent_mcp()

    alice = seed_users[0]
    ticket = Ticket(
        title="MCP visible ticket",
        description="Test",
        priority="low",
        status="Open",
        created_by=alice.id,
    )
    db_session.add(ticket)
    db_session.commit()
    db_session.refresh(ticket)

    gateway = build_ticket_gateway(db_session, alice.id)
    detail = gateway.get_ticket_details(ticket.id)
    assert detail["id"] == ticket.id
    assert detail["title"] == "MCP visible ticket"

    get_settings.cache_clear()
