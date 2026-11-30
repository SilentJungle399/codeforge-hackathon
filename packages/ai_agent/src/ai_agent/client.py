"""OpenAI-compatible streaming LLM client and deterministic fake client for tests."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Callable, Sequence
from typing import Any, Protocol

import httpx

from ai_agent.config import AgentConfig


class LLMClientError(Exception):
    """Customer-safe error raised by an LLM client without leaking secrets."""

    def __init__(self, code: str, customer_message: str) -> None:
        super().__init__(customer_message)
        self.code = code
        self.customer_message = customer_message


class LLMClient(Protocol):
    """Protocol for streaming chat-completion clients."""

    def stream_chat_completion(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Yield streamed text deltas for the given chat messages."""
        ...


class OpenAICompatibleClient:
    """Async streaming client for OpenAI-compatible `/chat/completions` endpoints."""

    def __init__(
        self,
        config: AgentConfig,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        config.validate_for_remote_call()
        self._config = config
        self._transport = transport

    async def stream_chat_completion(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Stream assistant text deltas from an OpenAI-compatible endpoint."""
        url = f"{self._config.llm_base_url.rstrip('/')}/chat/completions"
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self._config.llm_api_key:
            headers["Authorization"] = f"Bearer {self._config.llm_api_key}"

        payload: dict[str, Any] = {
            "model": self._config.llm_model,
            "messages": messages,
            "stream": True,
            "temperature": 0.1,
        }

        try:
            async with httpx.AsyncClient(
                timeout=self._config.llm_timeout_seconds,
                transport=self._transport,
            ) as client:
                async with client.stream("POST", url, headers=headers, json=payload) as response:
                    if response.status_code >= 400:
                        raise LLMClientError(
                            "LLM_UPSTREAM_ERROR",
                            "The assistant service is temporarily unavailable. Please try again or request human assistance.",
                        )

                    async for raw_line in response.aiter_lines():
                        line = raw_line.strip()
                        if not line or not line.startswith("data:"):
                            continue
                        data_str = line[5:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                        except json.JSONDecodeError as exc:
                            raise LLMClientError(
                                "LLM_INVALID_STREAM",
                                "The assistant returned an unreadable response. Please try again.",
                            ) from exc

                        choices = chunk.get("choices") or []
                        if not choices:
                            continue
                        delta = choices[0].get("delta") or {}
                        text = delta.get("content")
                        if isinstance(text, str) and text:
                            yield text
        except LLMClientError:
            raise
        except httpx.TimeoutException as exc:
            raise LLMClientError(
                "LLM_TIMEOUT",
                "The assistant timed out while generating a response. Please try again.",
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMClientError(
                "LLM_CONNECTION_ERROR",
                "Could not reach the assistant service. Please try again later.",
            ) from exc


class FakeLLMClient:
    """Deterministic fake streaming client for unit tests and offline demos."""

    def __init__(
        self,
        chunks: Sequence[str] | None = None,
        *,
        responder: Callable[[list[dict[str, str]]], Sequence[str]] | None = None,
        error: Exception | None = None,
    ) -> None:
        self._chunks = list(chunks) if chunks is not None else []
        self._responder = responder
        self._error = error
        self.recorded_messages: list[list[dict[str, str]]] = []

    async def stream_chat_completion(self, messages: list[dict[str, str]]) -> AsyncIterator[str]:
        """Yield configured chunks or raise configured error."""
        self.recorded_messages.append(messages)
        if self._error is not None:
            raise self._error

        to_yield = self._responder(messages) if self._responder is not None else self._chunks
        for chunk in to_yield:
            if chunk:
                yield chunk
