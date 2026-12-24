"""Parse MCP tool call results."""

from __future__ import annotations

import json
from typing import Any

from mcp.types import CallToolResult


def extract_error_message(result: CallToolResult) -> str:
    for block in result.content or []:
        text = getattr(block, "text", None)
        if text:
            return str(text)
    return "Tool execution failed."


def parse_tool_payload(result: CallToolResult) -> Any:
    structured = getattr(result, "structuredContent", None)
    if structured is not None:
        return structured
    if not result.content:
        return None
    text = getattr(result.content[0], "text", "")
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text
