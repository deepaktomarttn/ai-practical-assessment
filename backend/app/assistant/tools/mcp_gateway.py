"""Invoke ticket tools through the stdio MCP server."""

from __future__ import annotations

import asyncio
import logging
import os
import sys
from pathlib import Path
from typing import Any, cast

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.assistant.tools.mcp_payload import extract_error_message, parse_tool_payload
from app.assistant.tools.ticket_tools import ToolExecutionError
from app.core.config import settings

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parents[3]


class MCPTicketGateway:
    def __init__(self, user_id: int) -> None:
        self._user_id = user_id

    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._call_tool(
                "get_ticket_details",
                {"ticket_id": ticket_id, "user_id": self._user_id},
            ),
        )

    def search_tickets(self, query: str) -> list[dict[str, Any]]:
        result = self._call_tool(
            "search_tickets",
            {"query": query, "user_id": self._user_id},
        )
        return result if isinstance(result, list) else []

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._call_tool(
                "create_ticket",
                {
                    "title": title,
                    "description": description,
                    "priority": priority,
                    "user_id": self._user_id,
                    "confirmed": confirmed,
                },
            ),
        )

    def add_ticket_comment(self, ticket_id: int, comment: str) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._call_tool(
                "add_ticket_comment",
                {
                    "ticket_id": ticket_id,
                    "comment": comment,
                    "user_id": self._user_id,
                },
            ),
        )

    def update_ticket_status(
        self,
        ticket_id: int,
        status: str,
        *,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._call_tool(
                "update_ticket_status",
                {
                    "ticket_id": ticket_id,
                    "status": status,
                    "user_id": self._user_id,
                    "confirmed": confirmed,
                },
            ),
        )

    def update_ticket(
        self,
        ticket_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: str | None = None,
        confirmed: bool = False,
    ) -> dict[str, Any]:
        arguments: dict[str, Any] = {
            "ticket_id": ticket_id,
            "user_id": self._user_id,
            "confirmed": confirmed,
        }
        if title is not None:
            arguments["title"] = title
        if description is not None:
            arguments["description"] = description
        if priority is not None:
            arguments["priority"] = priority
        return cast(dict[str, Any], self._call_tool("update_ticket", arguments))

    def _call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        logger.info(
            "MCP tool=%s user_id=%s",
            name,
            self._user_id,
        )
        try:
            return asyncio.run(self._call_tool_async(name, arguments))
        except ToolExecutionError:
            raise
        except Exception as exc:
            logger.exception("MCP tool %s failed", name)
            raise ToolExecutionError(
                "The ticket service is unavailable; please try again later.",
                retryable=True,
            ) from exc

    async def _call_tool_async(self, name: str, arguments: dict[str, Any]) -> Any:
        if settings.assistant_mcp_persistent:
            from app.assistant.tools.mcp_session import get_mcp_session_manager

            manager = get_mcp_session_manager()
            if manager.is_running():
                return manager.call_tool(name, arguments)

        env = os.environ.copy()
        env["DATABASE_URL"] = settings.database_url
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.ticket_mcp"],
            cwd=str(BACKEND_ROOT),
            env=env,
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool(name, arguments)
                if result.isError:
                    message = extract_error_message(result)
                    raise ToolExecutionError(message)
                return parse_tool_payload(result)
