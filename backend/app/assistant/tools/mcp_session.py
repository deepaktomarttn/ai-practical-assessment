"""Long-lived MCP stdio session (one subprocess per API process)."""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import threading
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.assistant.tools.mcp_payload import extract_error_message, parse_tool_payload
from app.assistant.tools.ticket_tools import ToolExecutionError
from app.core.config import settings

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parents[3]


class PersistentMCPSessionManager:
    """Keeps a single MCP ClientSession on a dedicated asyncio event-loop thread."""

    def __init__(self) -> None:
        self._thread: threading.Thread | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._session: ClientSession | None = None
        self._ready = threading.Event()
        self._stop = threading.Event()
        self._lock = threading.Lock()

    def is_running(self) -> bool:
        return (
            self._ready.is_set()
            and not self._stop.is_set()
            and self._session is not None
        )

    def start(self) -> None:
        with self._lock:
            if self.is_running():
                return
            self._stop.clear()
            self._ready.clear()
            self._thread = threading.Thread(
                target=self._run_thread, name="mcp-stdio", daemon=True
            )
            self._thread.start()
        if not self._ready.wait(timeout=60):
            raise RuntimeError("Timed out waiting for MCP server to initialize")
        logger.info("Persistent MCP stdio session started")

    def stop(self) -> None:
        with self._lock:
            if not self._thread or not self._thread.is_alive():
                return
            self._stop.set()
            if self._loop and self._loop.is_running():
                self._loop.call_soon_threadsafe(lambda: None)
        self._thread.join(timeout=15)
        self._thread = None
        self._loop = None
        self._session = None
        self._ready.clear()
        logger.info("Persistent MCP stdio session stopped")

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        if not self.is_running() or self._loop is None:
            raise ToolExecutionError(
                "The ticket service is unavailable; please try again later.",
                retryable=True,
            )

        future = asyncio.run_coroutine_threadsafe(
            self._call_tool_async(name, arguments),
            self._loop,
        )
        try:
            return future.result(timeout=120)
        except Exception as exc:
            logger.exception("Persistent MCP tool %s failed", name)
            if isinstance(exc, ToolExecutionError):
                raise
            raise ToolExecutionError(
                "The ticket service is unavailable; please try again later.",
                retryable=True,
            ) from exc

    async def _call_tool_async(self, name: str, arguments: dict[str, Any]) -> Any:
        if self._session is None:
            raise ToolExecutionError(
                "The ticket service is unavailable; please try again later.",
                retryable=True,
            )
        result = await self._session.call_tool(name, arguments)
        if result.isError:
            raise ToolExecutionError(extract_error_message(result))
        return parse_tool_payload(result)

    def _run_thread(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self._loop = loop
        try:
            loop.run_until_complete(self._maintain_session())
        finally:
            loop.close()

    async def _maintain_session(self) -> None:
        env = os.environ.copy()
        env["DATABASE_URL"] = settings.database_url
        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.ticket_mcp"],
            cwd=str(BACKEND_ROOT),
            env=env,
        )
        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    self._session = session
                    self._ready.set()
                    while not self._stop.is_set():
                        await asyncio.sleep(0.1)
        except Exception:
            logger.exception("MCP session worker exited")
            self._ready.set()
        finally:
            self._session = None


_manager: PersistentMCPSessionManager | None = None


def get_mcp_session_manager() -> PersistentMCPSessionManager:
    global _manager
    if _manager is None:
        _manager = PersistentMCPSessionManager()
    return _manager


def start_persistent_mcp_if_enabled() -> None:
    if not settings.assistant_use_mcp or not settings.assistant_mcp_persistent:
        return
    get_mcp_session_manager().start()


def stop_persistent_mcp() -> None:
    global _manager
    if _manager is not None:
        _manager.stop()
        _manager = None


def reset_mcp_session_manager_for_tests() -> None:
    """Allow tests to tear down any background MCP thread."""
    stop_persistent_mcp()
