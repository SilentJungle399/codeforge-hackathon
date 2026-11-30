"""Shared backend-to-agent request and event contract plus a deterministic stub."""

from dataclasses import dataclass
from typing import AsyncIterator, Literal


@dataclass
class AgentRequest:
    request_id: str
    conversation_id: str
    product_id: str | None
    stage: dict
    field: dict
    relevant_customer_context: dict
    conversation_history: list[dict]
    user_message: str
    grounding_context: list[dict]


@dataclass
class AgentEvent:
    type: Literal["token", "source", "complete", "needs_human", "error"]
    text: str = ""
    source_id: str = ""
    title: str = ""
    reason_code: str = ""
    code: str = ""
    message: str = ""


async def stream_agent(request: AgentRequest) -> AsyncIterator[AgentEvent]:
    """Yield deterministic events; fail closed when no approved grounding exists."""
    if not request.grounding_context:
        yield AgentEvent(
            type="needs_human",
            text=(
                "I cannot answer this reliably from the approved information "
                "available. Please contact a human representative."
            ),
            reason_code="INSUFFICIENT_APPROVED_INFORMATION",
        )
        return

    answer = (
        "I can help explain this field using the approved information available. "
        + request.grounding_context[0]["content"]
    )
    for offset in range(0, len(answer), 32):
        yield AgentEvent(type="token", text=answer[offset : offset + 32])

    for record in request.grounding_context:
        for source_id in record.get("source_ids", []):
            yield AgentEvent(
                type="source",
                source_id=source_id,
                title=record["title"],
            )

    yield AgentEvent(type="complete")
