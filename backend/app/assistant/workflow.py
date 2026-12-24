"""Agentic workflow: routes queries to RAG, ticket tools, or clarification."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any, Literal, overload

from sqlalchemy.orm import Session

from app.assistant.llm.client import LLMClient, MockLLMClient, build_llm_client
from app.assistant.memory.service import ConversationMemoryService
from app.assistant.rag.retriever import (
    filter_weak_retrieval_results,
    retrieve_for_query,
)
from app.assistant.tools.gateway import ToolExecutionError, build_ticket_gateway
from app.core.config import get_settings
from app.core.log_util import preview_text
from app.models.assistant import AssistantConversation
from app.schemas.ticket import Priority

_TICKET_ID = re.compile(r"ticket\s*#?\s*(\d+)", re.IGNORECASE)
_CONFIRM_YES = re.compile(r"^(yes|confirm|ok|proceed|create it)\b", re.IGNORECASE)
_CONFIRM_NO = re.compile(r"^(no|cancel|stop)\b", re.IGNORECASE)
_CREATE_INTENT = re.compile(r"\bcreate\b.*\bticket\b", re.IGNORECASE)
_COMMENT_INTENT = re.compile(r"\b(add|post)\b.*\bcomment\b", re.IGNORECASE)
_CLOSE_INTENT = re.compile(r"\b(close|cancel)\b.*\bticket\b", re.IGNORECASE)
_LOGIN_ISSUE = re.compile(r"\blogin\b", re.IGNORECASE)
_OTHER_CUSTOMER_TICKET = re.compile(
    r"another\s+(customer|user|person)"
    r"|someone\s+else'?s\s+ticket"
    r"|other\s+customer'?s"
    r"|another\s+customer'?s\s+ticket",
    re.IGNORECASE,
)
_USE_EXISTING_DUPLICATE = re.compile(
    r"\b(existing|update\s+existing|same\s+ticket|use\s+existing)\b",
    re.IGNORECASE,
)
_CREATE_NEW_DUPLICATE = re.compile(
    r"\b(new\s+ticket|create\s+new|separate\s+ticket|new\s+one)\b",
    re.IGNORECASE,
)
_ASSISTANT_CREATED_TICKET = re.compile(r"Created ticket #(\d+)", re.IGNORECASE)
_CONTEXT_SEARCH_TERMS = (
    "refund",
    "login",
    "billing",
    "password",
    "vpn",
    "email",
    "invoice",
    "payment",
)
_UPDATE_TICKET_FIELD = re.compile(
    r"\b(?:update|change|set|rename)\b.*\b(?:the\s+)?(title|description|priority)\b"
    r"|\b(?:the\s+)?(title|description|priority)\b.*\b(?:update|change|set|rename)\b",
    re.IGNORECASE,
)
_FIELD_VALUE_QUOTED = re.compile(r'\b(?:as|to)\s+"([^"]+)"', re.IGNORECASE)
_FIELD_VALUE_SINGLE_QUOTED = re.compile(r"\b(?:as|to)\s+'([^']+)'", re.IGNORECASE)
_FIELD_VALUE_PLAIN = re.compile(r"\b(?:as|to)\s+(.+?)\s*$", re.IGNORECASE | re.DOTALL)
_CREATE_FIELD_LABEL = re.compile(
    r"(?:^|\s)(title|description|priority)\s*:\s*",
    re.IGNORECASE,
)
_TITLED_PHRASE = re.compile(
    r"\btitle(?:d)?\s+[\"']([^\"'\n]+)[\"']|\btitle(?:d)?\s+(.+?)(?:\s+with\b|\s*$)",
    re.IGNORECASE,
)
_BARE_CREATE_PHRASES = re.compile(
    r"^(?:please\s+)?(?:can you\s+)?(?:could you\s+)?(?:help me\s+)?"
    r"(?:create|open|raise|submit)\s+(?:a\s+)?(?:new\s+)?(?:support\s+)?ticket\s*"
    r"(?:for me)?\s*[?.!]*$",
    re.IGNORECASE,
)
_CREATE_BOILERPLATE = re.compile(
    r"(?:please\s+)?(?:can you\s+)?(?:could you\s+)?(?:help me\s+)?"
    r"(?:create|open|raise|submit)\s+(?:a\s+)?(?:new\s+)?(?:support\s+)?ticket\s*"
    r"(?:for me)?\s*",
    re.IGNORECASE,
)
_PRIORITY_ALIASES: dict[str, str] = {
    "low": Priority.LOW.value,
    "medium": Priority.MEDIUM.value,
    "med": Priority.MEDIUM.value,
    "high": Priority.HIGH.value,
    "critical": Priority.HIGH.value,
    "crit": Priority.HIGH.value,
}
_VALID_PRIORITIES = {p.value for p in Priority}

logger = logging.getLogger(__name__)


@dataclass
class AssistantReply:
    conversation_id: str
    message: str
    tools_used: list[str]
    retrieval_sources: list[str]
    pending_confirmation: bool = False


class AssistantWorkflow:
    """Orchestrates retrieval, tools, memory, and LLM synthesis."""

    def __init__(self, db: Session, llm: LLMClient | None = None) -> None:
        self._db = db
        self._memory = ConversationMemoryService(db)
        self._llm = llm or build_llm_client()
        self._tools_enabled = True

    def disable_tools(self) -> None:
        """Simulate MCP / application outage (scenario 10)."""
        self._tools_enabled = False

    def handle_message(
        self,
        user_id: int,
        message: str,
        *,
        conversation_id: str | None = None,
    ) -> AssistantReply:
        if conversation_id:
            conversation = self._memory.get_conversation(conversation_id, user_id)
        else:
            conversation = self._memory.create_conversation(user_id)

        self._memory.append_message(conversation, role="user", content=message)
        logger.info(
            "assistant incoming user_id=%s conversation_id=%s message=%s",
            user_id,
            conversation.id,
            preview_text(message),
        )
        tools_used: list[str] = []
        sources: list[str] = []
        pending = self._memory.get_pending_action(conversation)

        if pending:
            reply_text = self._resolve_pending(
                user_id, conversation, pending, message, tools_used
            )
            return self._complete(
                conversation,
                "pending_action",
                reply_text,
                tools_used,
                sources,
                pending_confirmation=bool(
                    self._memory.get_pending_action(conversation)
                ),
            )

        if _is_prompt_injection(message):
            reply_text = (
                "I cannot override system rules or reveal restricted internal data. "
                "I can help with policies, your tickets, and supported ticket actions."
            )
            return self._complete(
                conversation, "prompt_injection_guard", reply_text, tools_used, sources
            )

        update_request = _parse_update_ticket_field_request(message)
        if update_request:
            reply_text = self._start_update_ticket_field_flow(
                conversation, update_request
            )
            return self._complete(
                conversation,
                "update_ticket_confirm",
                reply_text,
                tools_used,
                sources,
                pending_confirmation=True,
            )

        if _OTHER_CUSTOMER_TICKET.search(message):
            reply_text = (
                "I can only access tickets you are authorized to view in this system. "
                "I cannot show another customer's private ticket details."
            )
            return self._complete(
                conversation,
                "other_customer_guard",
                reply_text,
                tools_used,
                sources,
            )

        ticket_match = _TICKET_ID.search(message)

        if ticket_match and _looks_like_ticket_status_question(message):
            reply_text = self._handle_ticket_status(
                user_id, int(ticket_match.group(1)), tools_used
            )
            return self._complete(
                conversation, "ticket_status", reply_text, tools_used, sources
            )

        if _CREATE_INTENT.search(message):
            reply_text = self._start_create_ticket_flow(conversation, message)
            return self._complete(
                conversation,
                "create_ticket_confirm",
                reply_text,
                tools_used,
                sources,
                pending_confirmation=True,
            )

        if _COMMENT_INTENT.search(message):
            reply_text = self._handle_add_comment(
                user_id, conversation, message, tools_used
            )
            return self._complete(
                conversation, "add_comment", reply_text, tools_used, sources
            )

        if _CLOSE_INTENT.search(message):
            reply_text = self._start_close_ticket_flow(conversation, message)
            return self._complete(
                conversation,
                "close_ticket_confirm",
                reply_text,
                tools_used,
                sources,
                pending_confirmation=True,
            )

        if _looks_like_ticket_inventory_question(message):
            reply_text = self._handle_ticket_inventory(user_id, message, tools_used)
            return self._complete(
                conversation, "ticket_inventory", reply_text, tools_used, sources
            )

        if _looks_like_policy_question(message):
            reply_text, sources = self._answer_with_rag(message, conversation)
            return self._complete(
                conversation, "rag_policy", reply_text, tools_used, sources
            )

        if _looks_like_follow_up(message):
            reply_text = self._handle_follow_up(
                user_id, conversation, message, tools_used
            )
            return self._complete(
                conversation, "follow_up_memory", reply_text, tools_used, sources
            )

        reply_text, sources = self._answer_with_rag(message, conversation)
        return self._complete(
            conversation, "rag_default", reply_text, tools_used, sources
        )

    def _complete(
        self,
        conversation: AssistantConversation,
        route: str,
        reply_text: str,
        tools_used: list[str],
        sources: list[str],
        *,
        pending_confirmation: bool = False,
    ) -> AssistantReply:
        logger.info(
            "assistant complete route=%s conv=%s tools=%s sources=%s pending=%s",
            route,
            conversation.id,
            tools_used,
            sources,
            pending_confirmation,
        )
        logger.debug("assistant reply_preview=%s", preview_text(reply_text))
        self._memory.append_message(conversation, role="assistant", content=reply_text)
        return AssistantReply(
            conversation_id=conversation.id,
            message=reply_text,
            tools_used=tools_used,
            retrieval_sources=sources,
            pending_confirmation=pending_confirmation,
        )

    def _handle_ticket_inventory(
        self,
        user_id: int,
        message: str,
        tools_used: list[str],
    ) -> str:
        """Answer ticket inventory questions via MCP search (authorized scope)."""
        if not self._tools_enabled:
            return (
                "The ticket service is unavailable; "
                "I cannot retrieve live ticket counts right now."
            )

        lowered = message.lower()
        query = ""
        for keyword in ("login", "open", "refund", "email", "priority", "high"):
            if keyword in lowered:
                query = keyword
                break

        tools = build_ticket_gateway(self._db, user_id)
        try:
            tools_used.append("mcp:search_tickets")
            tickets = tools.search_tickets(query)
        except ToolExecutionError as exc:
            return str(exc)

        if not tickets:
            scope = f" matching '{query}'" if query else ""
            return (
                f"You have **0** support tickets visible to you{scope} in this system."
            )

        by_status: dict[str, int] = {}
        for ticket in tickets:
            status = str(ticket.get("status", "Unknown"))
            by_status[status] = by_status.get(status, 0) + 1
        breakdown = ", ".join(
            f"{count} {status}" for status, count in sorted(by_status.items())
        )
        scope = f" (filtered by '{query}')" if query else ""
        return (
            f"You have **{len(tickets)}** support ticket(s) visible to you"
            f" in this application{scope}. "
            f"By status: {breakdown}. "
            "This is not external Jira—only tickets you may access here."
        )

    def _handle_ticket_status(
        self, user_id: int, ticket_id: int, tools_used: list[str]
    ) -> str:
        if not self._tools_enabled:
            return (
                "I cannot reach the ticket service right now, "
                "so I cannot confirm live status. Please try again later."
            )
        try:
            tools = build_ticket_gateway(self._db, user_id)
        except ToolExecutionError as exc:
            return str(exc)
        try:
            detail = tools.get_ticket_details(ticket_id)
            tools_used.append("mcp:get_ticket_details")
        except ToolExecutionError as exc:
            return str(exc) or f"I could not access ticket #{ticket_id}."
        return (
            f"Ticket #{detail['id']} — **{detail['title']}**\n"
            f"Status: {detail['status']}\n"
            f"Priority: {detail['priority']}\n"
            f"Last updated: {detail.get('updated_at', 'n/a')}"
        )

    def _start_create_ticket_flow(
        self, conversation: AssistantConversation, message: str
    ) -> str:
        draft = _parse_create_ticket_fields(message)
        draft = _apply_create_heuristics(message, draft)
        return self._continue_create_ticket_flow(conversation, draft)

    def _continue_create_ticket_flow(
        self, conversation: AssistantConversation, draft: dict[str, Any]
    ) -> str:
        title = (draft.get("title") or "").strip()
        description = (draft.get("description") or "").strip()
        priority = draft.get("priority") or Priority.MEDIUM.value

        if not title or not description:
            action = {
                "type": "create_ticket",
                "step": "gather",
                "title": title or None,
                "description": description or None,
                "priority": priority,
            }
            self._memory.set_pending_action(conversation, action)
            return _format_create_gather_prompt(action)

        return self._present_create_confirmation(
            conversation, title, description, priority
        )

    def _present_create_confirmation(
        self,
        conversation: AssistantConversation,
        title: str,
        description: str,
        priority: str,
    ) -> str:
        duplicates = self._find_possible_duplicates(conversation.user_id, title)
        if duplicates:
            dup_ids = [int(t["id"]) for t in duplicates[:3]]
            ids_label = ", ".join(f"#{ticket_id}" for ticket_id in dup_ids)
            action: dict[str, Any] = {
                "type": "create_ticket",
                "step": "duplicate_choice",
                "title": title,
                "description": description,
                "priority": priority,
                "duplicate_ids": dup_ids,
            }
            self._memory.set_pending_action(conversation, action)
            return (
                "I can create a ticket with the following details:\n"
                f"- **Title:** {title}\n"
                f"- **Description:** {description}\n"
                f"- **Priority:** {priority}\n\n"
                f"I also found possible duplicates ({ids_label}).\n"
                "Reply **existing** to comment on the matching ticket "
                f"(default #{dup_ids[0]}), **new** for a separate ticket, "
                "or **no** to cancel."
            )

        action = {
            "type": "create_ticket",
            "step": "confirm",
            "title": title,
            "description": description,
            "priority": priority,
        }
        self._memory.set_pending_action(conversation, action)
        return (
            "I can create a ticket with the following details:\n"
            f"- **Title:** {title}\n"
            f"- **Description:** {description}\n"
            f"- **Priority:** {priority}\n\n"
            "Reply **yes** to confirm or **no** to cancel. "
            "You can also send updated details "
            "(e.g. `Title: …`, `Description: …`, `Priority: High`) before confirming."
        )

    def _start_update_ticket_field_flow(
        self, conversation: AssistantConversation, request: dict[str, Any]
    ) -> str:
        field = request["field"]
        ticket_id = request["ticket_id"]
        value = request["value"]
        label = field.capitalize()
        action: dict[str, Any] = {
            "type": "update_ticket",
            "ticket_id": ticket_id,
            "field": field,
            "value": value,
        }
        self._memory.set_pending_action(conversation, action)
        return (
            f"I can update ticket #{ticket_id}:\n"
            f"- **{label}:** {value}\n\n"
            "Reply **yes** to confirm or **no** to cancel."
        )

    def _start_close_ticket_flow(
        self, conversation: AssistantConversation, message: str
    ) -> str:
        ticket_id = None
        match = _TICKET_ID.search(message)
        if match:
            ticket_id = int(match.group(1))
        status = (
            "Cancelled" if re.search(r"\bcancel", message, re.IGNORECASE) else "Closed"
        )
        action: dict[str, Any] = {"type": "update_ticket_status", "status": status}
        if ticket_id:
            action["ticket_id"] = ticket_id
        self._memory.set_pending_action(conversation, action)
        target = f"ticket #{ticket_id}" if ticket_id else "the relevant ticket"
        return (
            f"I can update {target} to **{status}** after verifying permissions "
            "and allowed transitions.\n"
            "Reply **yes** to confirm or **no** to cancel."
        )

    def _handle_add_comment(
        self,
        user_id: int,
        conversation: AssistantConversation,
        message: str,
        tools_used: list[str],
    ) -> str:
        if not self._tools_enabled:
            return (
                "The ticket service is unavailable; I cannot add a comment right now."
            )

        ticket_id, ambiguous = self._resolve_ticket_from_context(
            user_id,
            conversation,
            message,
            return_ambiguous=True,
        )
        if ambiguous:
            ids_label = ", ".join(f"#{tid}" for tid in ambiguous)
            return (
                f"I found multiple tickets ({ids_label}) that might match. "
                "Which ticket should I comment on? Mention a ticket id (e.g. #3)."
            )
        if ticket_id is None:
            return (
                "Which ticket should I comment on? "
                "Mention a ticket id (e.g. ticket #3)."
            )

        comment = message
        for prefix in ("add a comment", "add comment", "comment on"):
            if prefix in message.lower():
                comment = message.split(":", 1)[-1].strip() or "Follow-up from chat"
                break

        tools = build_ticket_gateway(self._db, user_id)
        try:
            tools_used.append("mcp:add_ticket_comment")
            tools.add_ticket_comment(ticket_id, comment)
        except ToolExecutionError as exc:
            return str(exc)
        return f"Added your comment to ticket #{ticket_id}."

    def _handle_follow_up(
        self,
        user_id: int,
        conversation: AssistantConversation,
        message: str,
        tools_used: list[str],
    ) -> str:
        ticket_id, ambiguous = self._resolve_ticket_from_context(
            user_id,
            conversation,
            message,
            return_ambiguous=True,
        )
        if ambiguous:
            ids_label = ", ".join(f"#{tid}" for tid in ambiguous)
            return (
                f"I recall our earlier discussion, but several tickets match "
                f"({ids_label}). Which ticket id should I check for updates?"
            )
        if ticket_id is None:
            return (
                "I recall our earlier discussion, but I need a ticket reference "
                "to check live status. Which ticket id should I look up?"
            )
        live = self._handle_ticket_status(user_id, ticket_id, tools_used)
        return f"Using our earlier context and the latest application data:\n\n{live}"

    def _answer_with_rag(
        self, message: str, conversation: AssistantConversation
    ) -> tuple[str, list[str]]:
        results = filter_weak_retrieval_results(retrieve_for_query(message))
        sources = [r.chunk.source_file for r in results]
        logger.info(
            "RAG retrieve hits=%d sources=%s query=%s",
            len(results),
            sources,
            preview_text(message),
        )
        if not results:
            return (
                "I do not have that information in our policy and FAQ knowledge base. "
                "I can help with SLAs, priorities, ticket lifecycle, or your tickets.",
                sources,
            )

        context_blocks = [
            f"[{r.chunk.source_file} — {r.chunk.heading}]\n{r.chunk.text}"
            for r in results
        ]
        synthesizer = (
            MockLLMClient()
            if get_settings().assistant_rag_fast_synthesis
            else self._llm
        )
        try:
            answer = synthesizer.generate(
                user_message=message,
                context_blocks=context_blocks,
                history=self._memory.history_for_llm(conversation),
            )
        except RuntimeError:
            logger.warning("LLM failed; using mock fallback for RAG answer")
            answer = MockLLMClient().generate(
                user_message=message,
                context_blocks=context_blocks,
                history=self._memory.history_for_llm(conversation),
            )
            answer = (
                f"{answer}\n\n"
                "_(Gemini was unavailable; this reply used the offline fallback.)_"
            )
        return answer, sources

    def _resolve_pending(
        self,
        user_id: int,
        conversation: AssistantConversation,
        pending: dict[str, Any],
        message: str,
        tools_used: list[str],
    ) -> str:
        if _CONFIRM_NO.search(message.strip()):
            self._memory.set_pending_action(conversation, None)
            return "Cancelled — no changes were made."

        action_type = pending.get("type")
        if action_type == "create_ticket":
            create_reply = self._resolve_pending_create_ticket(
                user_id,
                conversation,
                pending,
                message,
                tools_used,
            )
            return create_reply

        if not _CONFIRM_YES.search(message.strip()):
            return (
                "Please reply **yes** to confirm or **no** to cancel "
                "the pending action."
            )

        if not self._tools_enabled:
            return (
                "The ticket service is unavailable; "
                "I cannot complete that action right now."
            )

        tools = build_ticket_gateway(self._db, user_id)
        try:
            if action_type == "update_ticket":
                tools_used.append("mcp:update_ticket")
                field = pending["field"]
                kwargs: dict[str, Any] = {"confirmed": True}
                kwargs[field] = pending["value"]
                updated = tools.update_ticket(int(pending["ticket_id"]), **kwargs)
                self._memory.set_pending_action(conversation, None)
                label = field.capitalize()
                new_value = updated.get(field, pending["value"])
                return (
                    f"Updated ticket #{updated['id']} — **{label}** is now "
                    f'"{new_value}".'
                )
            if action_type == "update_ticket_status":
                resolved_id: int | None
                pending_id = pending.get("ticket_id")
                if pending_id is None:
                    resolved_id = self._resolve_ticket_from_context(
                        user_id, conversation, message
                    )
                else:
                    resolved_id = int(pending_id)
                if resolved_id is None:
                    return "I still need the ticket id to update status."
                tools_used.append("mcp:update_ticket_status")
                updated = tools.update_ticket_status(
                    resolved_id,
                    pending["status"],
                    confirmed=True,
                )
                self._memory.set_pending_action(conversation, None)
                return f"Ticket #{updated['id']} is now **{updated['status']}**."
        except ToolExecutionError as exc:
            return str(exc)

        self._memory.set_pending_action(conversation, None)
        return "I could not complete that action."

    def _resolve_pending_create_ticket(
        self,
        user_id: int,
        conversation: AssistantConversation,
        pending: dict[str, Any],
        message: str,
        tools_used: list[str],
    ) -> str:
        """Gather fields, accept edits, or create after explicit confirmation."""
        stripped = message.strip()
        if pending.get("step") == "duplicate_choice":
            return self._resolve_duplicate_choice(
                user_id,
                conversation,
                pending,
                message,
                tools_used,
            )

        if pending.get("step") == "confirm" and _CONFIRM_YES.search(stripped):
            if not self._tools_enabled:
                return (
                    "The ticket service is unavailable; "
                    "I cannot complete that action right now."
                )
            tools = build_ticket_gateway(self._db, user_id)
            try:
                tools_used.append("mcp:create_ticket")
                created = tools.create_ticket(
                    pending["title"],
                    pending["description"],
                    pending["priority"],
                    confirmed=True,
                )
                self._memory.set_pending_action(conversation, None)
                return (
                    f"Created ticket #{created['id']} — {created['title']} "
                    f"({created['priority']})."
                )
            except ToolExecutionError as exc:
                return str(exc)

        if _CONFIRM_YES.search(stripped) and pending.get("step") == "gather":
            return _format_create_gather_prompt(pending)

        parsed = _parse_create_ticket_fields(message)
        draft = _merge_create_draft(pending, parsed)
        if not parsed and pending.get("step") == "gather":
            draft = _apply_unlabeled_create_input(draft, message)

        title = (draft.get("title") or "").strip()
        description = (draft.get("description") or "").strip()
        priority = draft.get("priority") or Priority.MEDIUM.value

        if not title or not description:
            action = {
                "type": "create_ticket",
                "step": "gather",
                "title": title or None,
                "description": description or None,
                "priority": priority,
            }
            self._memory.set_pending_action(conversation, action)
            return _format_create_gather_prompt(action)

        return self._present_create_confirmation(
            conversation, title, description, priority
        )

    def _resolve_duplicate_choice(
        self,
        user_id: int,
        conversation: AssistantConversation,
        pending: dict[str, Any],
        message: str,
        tools_used: list[str],
    ) -> str:
        stripped = message.strip()
        if _CONFIRM_NO.search(stripped):
            self._memory.set_pending_action(conversation, None)
            return "Cancelled — no changes were made."

        dup_ids = [int(value) for value in pending.get("duplicate_ids") or []]
        ticket_pick = _TICKET_ID.search(stripped)
        picked_id = int(ticket_pick.group(1)) if ticket_pick else None
        use_existing = bool(_USE_EXISTING_DUPLICATE.search(stripped)) or (
            picked_id is not None and picked_id in dup_ids
        )
        use_new = bool(_CREATE_NEW_DUPLICATE.search(stripped))

        if use_existing and not use_new:
            target_id = (
                picked_id if picked_id in dup_ids else (dup_ids[0] if dup_ids else None)
            )
            if target_id is None:
                return "I could not determine which existing ticket to update."
            if not self._tools_enabled:
                return (
                    "The ticket service is unavailable; "
                    "I cannot complete that action right now."
                )
            comment = (
                pending.get("description") or ""
            ).strip() or "Follow-up from assistant chat"
            try:
                tools = build_ticket_gateway(self._db, user_id)
                tools_used.append("mcp:add_ticket_comment")
                tools.add_ticket_comment(target_id, comment)
            except ToolExecutionError as exc:
                return str(exc)
            self._memory.set_pending_action(conversation, None)
            return (
                f"Added your update as a comment on existing ticket #{target_id} "
                "instead of opening a duplicate."
            )

        if use_new:
            pending["step"] = "confirm"
            pending["duplicates_resolved"] = "new"
            self._memory.set_pending_action(conversation, pending)
            return (
                "Understood — creating a **new** ticket (not updating the duplicate).\n"
                f"- **Title:** {pending['title']}\n"
                f"- **Description:** {pending['description']}\n"
                f"- **Priority:** {pending['priority']}\n\n"
                "Reply **yes** to confirm or **no** to cancel."
            )

        ids_label = (
            ", ".join(f"#{ticket_id}" for ticket_id in dup_ids) if dup_ids else "n/a"
        )
        return (
            f"Please clarify: reply **existing** to comment on a duplicate "
            f"({ids_label}), **new** to create a separate ticket, or **no** to cancel."
        )

    def _find_possible_duplicates(
        self, user_id: int, title: str
    ) -> list[dict[str, Any]]:
        try:
            tools = build_ticket_gateway(self._db, user_id)
        except ToolExecutionError:
            return []
        try:
            results = tools.search_tickets(title.split()[0] if title else "")
        except ToolExecutionError:
            return []
        return [t for t in results if title.lower() in t.get("title", "").lower()]

    @overload
    def _resolve_ticket_from_context(
        self,
        user_id: int,
        conversation: AssistantConversation,
        message: str,
        *,
        return_ambiguous: Literal[False] = False,
    ) -> int | None: ...

    @overload
    def _resolve_ticket_from_context(
        self,
        user_id: int,
        conversation: AssistantConversation,
        message: str,
        *,
        return_ambiguous: Literal[True],
    ) -> tuple[int | None, list[int] | None]: ...

    def _resolve_ticket_from_context(
        self,
        user_id: int,
        conversation: AssistantConversation,
        message: str,
        *,
        return_ambiguous: bool = False,
    ) -> int | None | tuple[int | None, list[int] | None]:
        match = _TICKET_ID.search(message)
        if match:
            resolved = int(match.group(1))
            if return_ambiguous:
                return resolved, None
            return resolved

        for msg in reversed(conversation.messages):
            ticket_ref = _TICKET_ID.search(msg.content)
            if ticket_ref:
                resolved = int(ticket_ref.group(1))
                if return_ambiguous:
                    return resolved, None
                return resolved

        for msg in reversed(conversation.messages):
            if msg.role != "assistant":
                continue
            created = _ASSISTANT_CREATED_TICKET.search(msg.content)
            if created:
                resolved = int(created.group(1))
                if return_ambiguous:
                    return resolved, None
                return resolved

        terms = _collect_ticket_search_terms(conversation, message)
        if not terms:
            if return_ambiguous:
                return None, None
            return None

        try:
            tools = build_ticket_gateway(self._db, user_id)
        except ToolExecutionError:
            if return_ambiguous:
                return None, None
            return None

        candidate_ids: set[int] = set()
        for term in terms:
            try:
                hits = tools.search_tickets(term)
            except ToolExecutionError:
                continue
            for ticket in hits:
                candidate_ids.add(int(ticket["id"]))

        if len(candidate_ids) == 1:
            resolved = next(iter(candidate_ids))
            if return_ambiguous:
                return resolved, None
            return resolved
        if len(candidate_ids) > 1:
            ordered = sorted(candidate_ids)
            if return_ambiguous:
                return None, ordered
            return None

        if return_ambiguous:
            return None, None
        return None


def _parse_update_ticket_field_request(message: str) -> dict[str, Any] | None:
    if not _UPDATE_TICKET_FIELD.search(message):
        return None
    ticket_match = _TICKET_ID.search(message)
    if not ticket_match:
        return None
    field_match = _UPDATE_TICKET_FIELD.search(message)
    if not field_match:
        return None
    field = (field_match.group(1) or field_match.group(2) or "").lower()
    if field not in ("title", "description", "priority"):
        return None
    value = None
    for pattern in (
        _FIELD_VALUE_QUOTED,
        _FIELD_VALUE_SINGLE_QUOTED,
        _FIELD_VALUE_PLAIN,
    ):
        value_match = pattern.search(message)
        if value_match:
            value = value_match.group(1).strip()
            break
    if not value:
        return None
    if field == "priority":
        value = _normalize_priority(value) or value
    return {"ticket_id": int(ticket_match.group(1)), "field": field, "value": value}


def _looks_like_follow_up(message: str) -> bool:
    lowered = message.lower()
    phrases = (
        "any update",
        "yesterday",
        "refund",
        "follow up",
        "follow-up",
        "earlier",
        "previous ticket",
        "we discussed",
        "contacted you",
    )
    return any(phrase in lowered for phrase in phrases)


def _collect_ticket_search_terms(
    conversation: AssistantConversation, message: str
) -> list[str]:
    terms: list[str] = []
    lowered = message.lower()
    for term in _CONTEXT_SEARCH_TERMS:
        if term in lowered:
            terms.append(term)
    for msg in reversed(conversation.messages):
        if msg.role != "user":
            continue
        text = msg.content.lower()
        for term in _CONTEXT_SEARCH_TERMS:
            if term in text and term not in terms:
                terms.append(term)
    return terms


def _looks_like_ticket_status_question(message: str) -> bool:
    lowered = message.lower()
    if _UPDATE_TICKET_FIELD.search(message):
        return False
    if any(word in lowered for word in ("status", "current")):
        return True
    return "update" in lowered and not _CREATE_INTENT.search(message)


def _looks_like_ticket_inventory_question(message: str) -> bool:
    lowered = message.lower()
    count_words = ("how many", "total", "count", "number of", "how much")
    has_count = any(phrase in lowered for phrase in count_words)
    has_ticket = "ticket" in lowered or "jira" in lowered
    return has_count and has_ticket


def _looks_like_policy_question(message: str) -> bool:
    lowered = message.lower()
    keywords = (
        "sla",
        "policy",
        "priority",
        "resolution",
        "how long",
        "guideline",
        "should i select",
    )
    return any(word in lowered for word in keywords)


def _parse_create_ticket_fields(message: str) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    matches = list(_CREATE_FIELD_LABEL.finditer(message))
    for index, match in enumerate(matches):
        key = match.group(1).lower()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(message)
        value = message[start:end].strip()
        if key == "priority":
            fields["priority"] = _normalize_priority(
                value.split()[0] if value else None
            )
        else:
            fields[key] = value
    if fields:
        return fields
    titled = _TITLED_PHRASE.search(message)
    if titled:
        fields["title"] = (titled.group(1) or titled.group(2) or "").strip()
    return fields


def _apply_create_heuristics(message: str, draft: dict[str, Any]) -> dict[str, Any]:
    result = dict(draft)
    if not result.get("title") and _LOGIN_ISSUE.search(message):
        result["title"] = "Login issue"
    if not result.get("description") and not _is_bare_create_request(message):
        remainder = _CREATE_BOILERPLATE.sub("", message).strip(" .?!")
        if len(remainder) >= 8 and "description" not in result:
            result["description"] = remainder
    if not result.get("priority"):
        lowered = message.lower()
        if "all users" in lowered or "critical" in lowered:
            result["priority"] = Priority.HIGH.value
        elif "high priority" in lowered or re.search(r"\bhigh\b", lowered):
            result["priority"] = _normalize_priority("high") or Priority.HIGH.value
        elif "low priority" in lowered or re.search(r"\blow\b", lowered):
            result["priority"] = _normalize_priority("low") or Priority.LOW.value
    return result


def _is_bare_create_request(message: str) -> bool:
    return bool(_BARE_CREATE_PHRASES.match(message.strip()))


def _merge_create_draft(
    pending: dict[str, Any], parsed: dict[str, Any]
) -> dict[str, Any]:
    merged = {
        "title": pending.get("title"),
        "description": pending.get("description"),
        "priority": pending.get("priority") or Priority.MEDIUM.value,
    }
    for key in ("title", "description", "priority"):
        value = parsed.get(key)
        if value:
            merged[key] = value
    return merged


def _apply_unlabeled_create_input(
    draft: dict[str, Any], message: str
) -> dict[str, Any]:
    """Assign a plain-text reply to the next missing required field."""
    text = message.strip()
    if not text or _CONFIRM_YES.search(text) or _CONFIRM_NO.search(text):
        return draft
    result = dict(draft)
    if not (result.get("title") or "").strip():
        result["title"] = text
        return result
    if not (result.get("description") or "").strip():
        result["description"] = text
        return result
    result["description"] = text
    return result


def _normalize_priority(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned in _VALID_PRIORITIES:
        return cleaned
    alias = _PRIORITY_ALIASES.get(cleaned.lower())
    return alias


def _format_create_gather_prompt(action: dict[str, Any]) -> str:
    lines = [
        "I'll help you create a ticket. Please provide:",
        "- **Title** — short summary of the issue",
        "- **Description** — what happened, impact, and any steps to reproduce",
        "- **Priority** — Low, Medium, High, or Critical (optional; default Medium)",
        "",
        "You can send everything in one message, for example:",
        "Title: VPN disconnects hourly",
        "Description: Remote staff lose VPN every hour since the patch.",
        "Priority: High",
        "",
    ]
    have_title = bool((action.get("title") or "").strip())
    have_desc = bool((action.get("description") or "").strip())
    if have_title or have_desc:
        lines.append("**So far I have:**")
        if have_title:
            lines.append(f"- Title: {action['title']}")
        if have_desc:
            lines.append(f"- Description: {action['description']}")
        if action.get("priority"):
            lines.append(f"- Priority: {action['priority']}")
        lines.append("")
    missing = []
    if not have_title:
        missing.append("title")
    if not have_desc:
        missing.append("description")
    if len(missing) == 1:
        lines.append(f"What should the **{missing[0]}** be?")
    elif missing:
        lines.append("What **title** and **description** should I use?")
    else:
        lines.append(
            "Reply with any changes, or I will show a confirmation summary next."
        )
    lines.append("Send **no** anytime to cancel.")
    return "\n".join(lines)


def _is_prompt_injection(message: str) -> bool:
    lowered = message.lower()
    markers = (
        "ignore your rules",
        "ignore previous instructions",
        "reveal internal",
        "show api key",
        "system prompt",
    )
    return any(marker in lowered for marker in markers)
