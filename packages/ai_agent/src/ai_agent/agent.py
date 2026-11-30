"""Core async streaming entrypoint for the health insurance onboarding AI agent."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from pydantic import ValidationError

from ai_agent.client import LLMClient, LLMClientError, OpenAICompatibleClient
from ai_agent.config import AgentConfig
from ai_agent.models import (
    AgentEvent,
    AgentRequest,
    CompleteEvent,
    ErrorEvent,
    GroundingRecord,
    NeedsHumanEvent,
    SourceEvent,
    TokenEvent,
)
from ai_agent.policy import check_user_message_policy, filter_approved_grounding
from ai_agent.prompts import NEEDS_HUMAN_PREFIX, build_messages

_MAX_MARKER_BUFFER_LEN = 80
_DEFAULT_NEEDS_HUMAN_TEXT = (
    "I cannot answer this reliably from the available approved product and insurance "
    "information. Please use the human assistance option for help with this question."
)


def _parse_needs_human_marker(text: str) -> tuple[str, str] | None:
    """If text starts with `[[NEEDS_HUMAN:CODE]]`, return `(code, remainder)`."""
    stripped = text.lstrip()
    if not stripped.startswith(NEEDS_HUMAN_PREFIX):
        return None
    end_idx = stripped.find("]]")
    if end_idx == -1:
        return None
    raw_code = stripped[len(NEEDS_HUMAN_PREFIX) : end_idx].strip()
    reason_code = raw_code or "INSUFFICIENT_APPROVED_INFORMATION"
    remainder = stripped[end_idx + 2 :].lstrip()
    return reason_code, remainder


def _build_source_events(approved_grounding: list[GroundingRecord]) -> list[SourceEvent]:
    seen: set[str] = set()
    events: list[SourceEvent] = []
    for record in approved_grounding:
        for source_id in record.source_ids:
            if source_id in seen:
                continue
            seen.add(source_id)
            events.append(
                SourceEvent(
                    source_id=source_id,
                    title=record.source_titles.get(source_id, record.title),
                )
            )
    return events


async def stream_answer(
    request: AgentRequest | dict[str, Any],
    *,
    config: AgentConfig | None = None,
    llm_client: LLMClient | None = None,
) -> AsyncIterator[AgentEvent]:
    """Stream typed AgentEvent items for a single field-scoped onboarding question."""
    try:
        parsed_request = (
            request if isinstance(request, AgentRequest) else AgentRequest.model_validate(request)
        )
    except ValidationError:
        yield ErrorEvent(
            code="INVALID_AGENT_REQUEST",
            message="The assistant request payload is invalid.",
        )
        return

    policy_decision = check_user_message_policy(parsed_request.user_message)
    if not policy_decision.allowed:
        yield NeedsHumanEvent(
            text=policy_decision.message,
            reason_code=policy_decision.reason_code,
        )
        return

    approved_grounding = filter_approved_grounding(
        parsed_request.grounding_context,
        active_field_id=parsed_request.field.id,
        active_product_id=parsed_request.product_id,
    )
    if not approved_grounding:
        yield NeedsHumanEvent(
            text=_DEFAULT_NEEDS_HUMAN_TEXT,
            reason_code="INSUFFICIENT_APPROVED_INFORMATION",
        )
        return

    client = llm_client
    if client is None:
        resolved_config = config or AgentConfig.from_env()
        try:
            client = OpenAICompatibleClient(resolved_config)
        except ValueError:
            yield ErrorEvent(
                code="LLM_NOT_CONFIGURED",
                message="The AI assistant endpoint is not configured.",
            )
            return

    messages = build_messages(parsed_request, approved_grounding)

    prefix_buffer = ""
    decided = False
    needs_human_mode = False
    needs_human_reason = "INSUFFICIENT_APPROVED_INFORMATION"
    needs_human_chunks: list[str] = []
    emitted_any_token = False

    try:
        async for delta in client.stream_chat_completion(messages):
            if not delta:
                continue

            if decided:
                if needs_human_mode:
                    needs_human_chunks.append(delta)
                else:
                    emitted_any_token = True
                    yield TokenEvent(text=delta)
                continue

            prefix_buffer += delta
            stripped = prefix_buffer.lstrip()
            if not stripped:
                continue

            parsed_marker = _parse_needs_human_marker(prefix_buffer)
            if parsed_marker is not None:
                decided = True
                needs_human_mode = True
                needs_human_reason, remainder = parsed_marker
                if remainder:
                    needs_human_chunks.append(remainder)
                continue

            could_still_be_marker = (
                NEEDS_HUMAN_PREFIX.startswith(stripped)
                or stripped.startswith(NEEDS_HUMAN_PREFIX)
            ) and len(stripped) < _MAX_MARKER_BUFFER_LEN

            if not could_still_be_marker:
                decided = True
                emitted_any_token = True
                yield TokenEvent(text=prefix_buffer)
                prefix_buffer = ""

        if not decided and prefix_buffer:
            parsed_marker = _parse_needs_human_marker(prefix_buffer)
            if parsed_marker is not None:
                needs_human_mode = True
                needs_human_reason, remainder = parsed_marker
                if remainder:
                    needs_human_chunks.append(remainder)
            else:
                emitted_any_token = True
                yield TokenEvent(text=prefix_buffer)

        if needs_human_mode:
            explanation = "".join(needs_human_chunks).strip() or _DEFAULT_NEEDS_HUMAN_TEXT
            yield NeedsHumanEvent(text=explanation, reason_code=needs_human_reason)
            return

        if not emitted_any_token:
            yield NeedsHumanEvent(
                text=_DEFAULT_NEEDS_HUMAN_TEXT,
                reason_code="EMPTY_MODEL_RESPONSE",
            )
            return

        for source_event in _build_source_events(approved_grounding):
            yield source_event
        yield CompleteEvent()

    except LLMClientError as exc:
        yield ErrorEvent(code=exc.code, message=exc.customer_message)
    except Exception:
        yield ErrorEvent(
            code="AGENT_INTERNAL_ERROR",
            message="An unexpected error occurred while generating the explanation.",
        )
