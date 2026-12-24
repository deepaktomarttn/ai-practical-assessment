"""Pydantic schemas for the AI assistant API."""

from datetime import datetime

from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)
    conversation_id: str | None = None


class AssistantChatResponse(BaseModel):
    conversation_id: str
    reply: str
    tools_used: list[str] = Field(default_factory=list)
    retrieval_sources: list[str] = Field(default_factory=list)
    pending_confirmation: bool = False


class AssistantConversationSummary(BaseModel):
    id: str
    title: str
    updated_at: datetime
    message_count: int
    pending_confirmation: bool = False


class AssistantMessageItem(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime


class AssistantConversationDetail(BaseModel):
    id: str
    title: str
    messages: list[AssistantMessageItem]
    pending_confirmation: bool = False
