"""
MCP server exposing support ticket tools for the AI assistant.

Run from ``src/backend``::

    python -m mcp_server.ticket_mcp

Set ``DATABASE_URL`` (or default SQLite path) so tools use the application database.
The chat service should pass the authenticated ``user_id`` into each tool call; tools
enforce the same authorization rules as the REST API.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from mcp.server.fastmcp import FastMCP
from sqlalchemy.orm import Session

from app.assistant.tools.ticket_tools import TicketTools, ToolExecutionError
from app.db.session import SessionLocal

mcp = FastMCP("support-ticket-assistant")
logger = logging.getLogger("mcp.tickets")


def _with_session(user_id: int, fn, *, tool_name: str):
    db: Session = SessionLocal()
    try:
        logger.info("MCP %s user_id=%s", tool_name, user_id)
        result = fn(TicketTools(db, user_id))
        logger.info("MCP %s user_id=%s ok", tool_name, user_id)
        return result
    except ToolExecutionError as exc:
        logger.warning("MCP %s user_id=%s denied: %s", tool_name, user_id, exc)
        raise ValueError(str(exc)) from exc
    finally:
        db.close()


@mcp.tool()
def get_ticket_details(ticket_id: int, user_id: int) -> dict:
    """Return live ticket details for an authorized user."""
    return _with_session(
        user_id,
        lambda tools: tools.get_ticket_details(ticket_id),
        tool_name="get_ticket_details",
    )


@mcp.tool()
def search_tickets(query: str, user_id: int) -> list:
    """Search tickets visible to the authenticated user."""
    return _with_session(
        user_id,
        lambda tools: tools.search_tickets(query),
        tool_name="search_tickets",
    )


@mcp.tool()
def create_ticket(
    title: str,
    description: str,
    priority: str,
    user_id: int,
    confirmed: bool = False,
) -> dict:
    """Create a ticket after explicit confirmation."""
    return _with_session(
        user_id,
        lambda tools: tools.create_ticket(title, description, priority, confirmed=confirmed),
        tool_name="create_ticket",
    )


@mcp.tool()
def add_ticket_comment(ticket_id: int, comment: str, user_id: int) -> dict:
    """Add a comment to a ticket the user may access."""
    return _with_session(
        user_id,
        lambda tools: tools.add_ticket_comment(ticket_id, comment),
        tool_name="add_ticket_comment",
    )


@mcp.tool()
def update_ticket(
    ticket_id: int,
    user_id: int,
    confirmed: bool = False,
    title: str | None = None,
    description: str | None = None,
    priority: str | None = None,
) -> dict:
    """Update ticket title, description, or priority after explicit confirmation."""
    return _with_session(
        user_id,
        lambda tools: tools.update_ticket(
            ticket_id,
            title=title,
            description=description,
            priority=priority,
            confirmed=confirmed,
        ),
        tool_name="update_ticket",
    )


@mcp.tool()
def update_ticket_status(
    ticket_id: int,
    status: str,
    user_id: int,
    confirmed: bool = False,
) -> dict:
    """Update ticket status after explicit confirmation."""
    return _with_session(
        user_id,
        lambda tools: tools.update_ticket_status(ticket_id, status, confirmed=confirmed),
        tool_name="update_ticket_status",
    )


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    os.environ.setdefault("APP_ENV", "development")
    mcp.run()