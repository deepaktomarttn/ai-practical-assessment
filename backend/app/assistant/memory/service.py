"""Persistence for assistant conversation memory."""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.models import AssistantConversation, AssistantMessage


def _utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class ConversationMemoryService:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create_conversation(self, user_id: int) -> AssistantConversation:
        now = _utc_now()
        conversation = AssistantConversation(
            id=str(uuid.uuid4()),
            user_id=user_id,
            created_at=now,
            updated_at=now,
        )
        self._db.add(conversation)
        self._db.commit()
        self._db.refresh(conversation)
        return conversation

    def list_conversations(
        self, user_id: int, *, limit: int = 50
    ) -> list[AssistantConversation]:
        """List recent threads without eager-loading every message (sidebar titles)."""
        stmt = (
            select(AssistantConversation)
            .where(AssistantConversation.user_id == user_id)
            .order_by(AssistantConversation.updated_at.desc())
            .limit(limit)
        )
        return list(self._db.scalars(stmt).all())

    def count_messages(self, conversation_id: str) -> int:
        return (
            self._db.scalar(
                select(func.count())
                .select_from(AssistantMessage)
                .where(AssistantMessage.conversation_id == conversation_id)
            )
            or 0
        )

    def first_user_message_preview(self, conversation_id: str) -> str | None:
        return self._db.scalar(
            select(AssistantMessage.content)
            .where(
                AssistantMessage.conversation_id == conversation_id,
                AssistantMessage.role == "user",
            )
            .order_by(AssistantMessage.created_at.asc())
            .limit(1)
        )

    def get_conversation(
        self, conversation_id: str, user_id: int
    ) -> AssistantConversation:
        conversation = self._db.scalar(
            select(AssistantConversation)
            .options(selectinload(AssistantConversation.messages))
            .where(
                AssistantConversation.id == conversation_id,
                AssistantConversation.user_id == user_id,
            )
        )
        if conversation is None:
            raise ValueError("Conversation not found")
        return conversation

    def append_message(
        self,
        conversation: AssistantConversation,
        *,
        role: str,
        content: str,
    ) -> AssistantMessage:
        message = AssistantMessage(
            conversation_id=conversation.id,
            role=role,
            content=content,
            created_at=_utc_now(),
        )
        conversation.updated_at = _utc_now()
        self._db.add(message)
        self._db.commit()
        self._db.refresh(message)
        self._maybe_summarize(conversation)
        return message

    def history_for_llm(
        self, conversation: AssistantConversation
    ) -> list[dict[str, str]]:
        messages = list(conversation.messages)
        tail = messages[-settings.assistant_max_history_messages :]
        history = [
            {"role": message.role, "content": message.content} for message in tail
        ]
        if conversation.summary:
            history.insert(
                0,
                {
                    "role": "system",
                    "content": f"Conversation summary: {conversation.summary}",
                },
            )
        return history

    def get_pending_action(
        self, conversation: AssistantConversation
    ) -> dict[str, Any] | None:
        if not conversation.pending_action_json:
            return None
        loaded = json.loads(conversation.pending_action_json)
        if not isinstance(loaded, dict):
            return None
        return loaded

    def set_pending_action(
        self, conversation: AssistantConversation, action: dict[str, Any] | None
    ) -> None:
        conversation.pending_action_json = json.dumps(action) if action else None
        conversation.updated_at = _utc_now()
        self._db.commit()

    def _maybe_summarize(self, conversation: AssistantConversation) -> None:
        count = len(conversation.messages)
        if count < settings.assistant_summarize_after_messages:
            return
        if conversation.summary:
            return
        recent = conversation.messages[-6:]
        lines = [f"{m.role}: {m.content[:200]}" for m in recent]
        conversation.summary = " | ".join(lines)
        self._db.commit()
