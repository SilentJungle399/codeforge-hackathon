"""Adapter from the backend's trusted request to the importable AI package."""

from collections.abc import AsyncIterator

from ai_agent import AgentConfig, AgentEvent, AgentRequest, stream_answer

from .config import settings


def _agent_config() -> AgentConfig:
    """Pass API settings explicitly so the package uses the same deployment config."""
    return AgentConfig(
        llm_base_url=settings.llm_base_url,
        llm_api_key=settings.llm_api_key,
        llm_model=settings.llm_model,
        llm_timeout_seconds=settings.llm_timeout_seconds,
    )


async def stream_agent(request: AgentRequest) -> AsyncIterator[AgentEvent]:
    """Stream typed package events for one field-scoped conversation turn."""
    async for event in stream_answer(request, config=_agent_config()):
        yield event
