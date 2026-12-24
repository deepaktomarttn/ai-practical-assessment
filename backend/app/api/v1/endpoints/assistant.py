"""AI support assistant chat API."""

import logging

from fastapi import APIRouter, HTTPException

from app.api.deps import DbSession, RequireUserId
from app.assistant.memory.service import ConversationMemoryService
from app.assistant.workflow import AssistantWorkflow
from app.core.log_util import preview_text
from app.models.assistant import AssistantConversation
from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantConversationDetail,
    AssistantConversationSummary,
    AssistantMessageItem,
)

router = APIRouter(prefix="/assistant", tags=["assistant"])
logger = logging.getLogger(__name__)


def _title_from_text(text: str | None) -> str:
    if not text:
        return "New chat"
    cleaned = text.strip().replace("\n", " ")
    if len(cleaned) > 56:
        return f"{cleaned[:53]}…"
    return cleaned or "New chat"


def _conversation_title(
    conversation: AssistantConversation,
    memory: ConversationMemoryService,
) -> str:
    if conversation.messages:
        for message in conversation.messages:
            if message.role == "user":
                return _title_from_text(message.content)
    preview = memory.first_user_message_preview(conversation.id)
    return _title_from_text(preview)


def _conversation_summary(
    conversation: AssistantConversation,
    memory: ConversationMemoryService,
) -> AssistantConversationSummary:
    message_count = (
        len(conversation.messages)
        if conversation.messages
        else memory.count_messages(conversation.id)
    )
    return AssistantConversationSummary(
        id=conversation.id,
        title=_conversation_title(conversation, memory),
        updated_at=conversation.updated_at,
        message_count=message_count,
        pending_confirmation=bool(conversation.pending_action_json),
    )


@router.get("/conversations", response_model=list[AssistantConversationSummary])
def list_assistant_conversations(
    user_id: RequireUserId,
    db: DbSession,
) -> list[AssistantConversationSummary]:
    """List recent assistant chats for the sidebar."""
    memory = ConversationMemoryService(db)
    conversations = memory.list_conversations(user_id)
    return [_conversation_summary(c, memory) for c in conversations]


@router.get(
    "/conversations/{conversation_id}",
    response_model=AssistantConversationDetail,
)
def get_assistant_conversation(
    conversation_id: str,
    user_id: RequireUserId,
    db: DbSession,
) -> AssistantConversationDetail:
    """Load full message history for a selected chat."""
    memory = ConversationMemoryService(db)
    try:
        conversation = memory.get_conversation(conversation_id, user_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Conversation not found") from exc

    messages = [
        AssistantMessageItem(
            id=message.id,
            role=message.role,
            content=message.content,
            created_at=message.created_at,
        )
        for message in conversation.messages
    ]
    return AssistantConversationDetail(
        id=conversation.id,
        title=_conversation_title(conversation, memory),
        messages=messages,
        pending_confirmation=bool(conversation.pending_action_json),
    )


@router.post("/chat", response_model=AssistantChatResponse)
def assistant_chat(
    request: AssistantChatRequest,
    user_id: RequireUserId,
    db: DbSession,
) -> AssistantChatResponse:
    """Send a message to the support assistant (RAG + authorized ticket tools)."""
    logger.info(
        "assistant/chat user_id=%s conversation_id=%s message=%s",
        user_id,
        request.conversation_id,
        preview_text(request.message),
    )
    workflow = AssistantWorkflow(db)
    reply = workflow.handle_message(
        user_id,
        request.message,
        conversation_id=request.conversation_id,
    )
    return AssistantChatResponse(
        conversation_id=reply.conversation_id,
        reply=reply.message,
        tools_used=reply.tools_used,
        retrieval_sources=reply.retrieval_sources,
        pending_confirmation=reply.pending_confirmation,
    )
