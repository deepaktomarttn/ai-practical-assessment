"""Shared helpers for safe log messages (no secrets)."""


def preview_text(text: str, *, max_len: int = 160) -> str:
    """Single-line preview for log lines."""
    collapsed = " ".join(text.split())
    if len(collapsed) <= max_len:
        return collapsed
    return f"{collapsed[:max_len]}…"
