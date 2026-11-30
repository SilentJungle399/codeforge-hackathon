"""Shared request and event models for the health insurance onboarding AI agent."""

from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field


class StageContext(BaseModel):
    """Onboarding form stage metadata."""

    model_config = ConfigDict(extra="ignore")

    id: str
    label: str


class FieldContext(BaseModel):
    """Authoritative form field metadata supplied by the backend."""

    model_config = ConfigDict(extra="ignore")

    id: str
    label: str
    description: str = ""
    input_type: str = "text"
    options: list[Union[str, dict[str, Any]]] = Field(default_factory=list)


class ConversationMessage(BaseModel):
    """One turn in the active field's conversation history."""

    model_config = ConfigDict(extra="ignore")

    role: Literal["user", "assistant"]
    content: str


class GroundingRecord(BaseModel):
    """Approved company/product knowledge record supplied by the backend."""

    model_config = ConfigDict(extra="ignore")

    record_id: str
    title: str
    content: str
    source_ids: list[str] = Field(default_factory=list)
    source_titles: dict[str, str] = Field(default_factory=dict)
    status: str | None = None
    # Optional pack metadata: when supplied, enforce active-field relevance locally.
    applicable_field_ids: list[str] = Field(default_factory=list)
    applicable_product_ids: list[str] = Field(default_factory=list)


class AgentRequest(BaseModel):
    """Input contract matching PROJECT-SPEC.md Section 7.4."""

    model_config = ConfigDict(extra="ignore")

    request_id: str
    conversation_id: str
    product_id: str | None
    stage: StageContext
    field: FieldContext
    relevant_customer_context: dict[str, Any] = Field(default_factory=dict)
    conversation_history: list[ConversationMessage] = Field(default_factory=list)
    user_message: str
    grounding_context: list[GroundingRecord] = Field(default_factory=list)


class TokenEvent(BaseModel):
    """Streamed text fragment from the assistant."""

    type: Literal["token"] = "token"
    text: str


class SourceEvent(BaseModel):
    """Approved source reference used to ground the response."""

    type: Literal["source"] = "source"
    source_id: str
    title: str


class CompleteEvent(BaseModel):
    """Signals successful completion of the streamed response."""

    type: Literal["complete"] = "complete"


class NeedsHumanEvent(BaseModel):
    """Signals that the agent cannot answer reliably and human help is needed."""

    type: Literal["needs_human"] = "needs_human"
    text: str
    reason_code: str


class ErrorEvent(BaseModel):
    """Customer-safe error event emitted when processing fails."""

    type: Literal["error"] = "error"
    code: str
    message: str


AgentEvent = Annotated[
    Union[TokenEvent, SourceEvent, CompleteEvent, NeedsHumanEvent, ErrorEvent],
    Field(discriminator="type"),
]
