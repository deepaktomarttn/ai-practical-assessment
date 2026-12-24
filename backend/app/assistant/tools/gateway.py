"""Ticket tool access via in-process services or MCP."""

from __future__ import annotations

import logging
from typing import Any, NoReturn, Protocol

from sqlalchemy.orm import Session

from app.assistant.tools.ticket_tools import TicketTools, ToolExecutionError
from app.core.config import settings

logger = logging.getLogger(__name__)

_MCP_UNAVAILABLE_MSG = (
    "The ticket service is unavailable right now (MCP server not reachable). "
    "I cannot access live ticket data or make changes until it is restored."
)


class TicketToolGateway(Protocol):
    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]: ...

    def search_tickets(self, query: str) -> list[dict[str, Any]]: ...

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]: ...

    def add_ticket_comment(self, ticket_id: int, comment: str) -> dict[str, Any]: ...

    def update_ticket_status(
        self,
        ticket_id: int,
        status: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]: ...

    def update_ticket(
        self,
        ticket_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        confirmed: bool = False,
    ) -> dict[str, Any]: ...


class InProcessTicketGateway:
    """Direct service calls (tests and MCP-disabled mode)."""

    def __init__(self, db: Session, user_id: int) -> None:
        self._tools = TicketTools(db, user_id)

    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]:
        return self._tools.get_ticket_details(ticket_id)

    def search_tickets(self, query: str) -> list[dict[str, Any]]:
        return self._tools.search_tickets(query)

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        return self._tools.create_ticket(
            title, description, priority, confirmed=confirmed
        )

    def add_ticket_comment(self, ticket_id: int, comment: str) -> dict[str, Any]:
        return self._tools.add_ticket_comment(ticket_id, comment)

    def update_ticket_status(
        self,
        ticket_id: int,
        status: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        return self._tools.update_ticket_status(ticket_id, status, confirmed=confirmed)

    def update_ticket(
        self,
        ticket_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        return self._tools.update_ticket(
            ticket_id,
            title=title,
            description=description,
            priority=priority,
            confirmed=confirmed,
        )


class UnavailableTicketGateway:
    """Fails all tool calls when MCP is required but not running."""

    def __init__(self, user_id: int) -> None:
        self._user_id = user_id

    def _fail(self) -> NoReturn:
        raise ToolExecutionError(_MCP_UNAVAILABLE_MSG, retryable=True)

    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]:
        self._fail()

    def search_tickets(self, query: str) -> list[dict[str, Any]]:
        self._fail()

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        self._fail()

    def add_ticket_comment(self, ticket_id: int, comment: str) -> dict[str, Any]:
        self._fail()

    def update_ticket_status(
        self,
        ticket_id: int,
        status: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        self._fail()

    def update_ticket(
        self,
        ticket_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        self._fail()


def build_ticket_gateway(db: Session, user_id: int) -> TicketToolGateway:
    if settings.assistant_use_mcp:
        from app.assistant.tools.mcp_gateway import MCPTicketGateway
        from app.assistant.tools.mcp_session import get_mcp_session_manager

        if get_mcp_session_manager().is_running():
            logger.debug("ticket gateway=MCP user_id=%s", user_id)
            return MCPTicketGateway(user_id)
        if settings.assistant_mcp_inprocess_fallback:
            logger.warning(
                "MCP session not ready; in-process fallback enabled user_id=%s",
                user_id,
            )
            return InProcessTicketGateway(db, user_id)
        logger.warning("MCP session not ready; tools unavailable user_id=%s", user_id)
        return UnavailableTicketGateway(user_id)
    logger.debug("ticket gateway=in_process user_id=%s", user_id)
    return InProcessTicketGateway(db, user_id)


__all__ = [
    "TicketToolGateway",
    "InProcessTicketGateway",
    "UnavailableTicketGateway",
    "build_ticket_gateway",
    "ToolExecutionError",
]
