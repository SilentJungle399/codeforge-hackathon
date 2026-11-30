"""Browser-facing WebSocket endpoint for field-specific conversations."""

from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from .agent import AgentRequest, stream_agent
from .context import build_agent_request
from .db import AsyncSessionLocal
from .helpers import get_form_definition, index_form_fields
from .models import Application, ConnectionTicket, Conversation, Customer, Message

router = APIRouter()


async def send_error(websocket: WebSocket, code: str, message: str) -> None:
    await websocket.send_json({"type": "error", "code": code, "message": message})


@router.websocket("/api/v1/conversations/{conversation_id}/stream")
async def conversation_stream(websocket: WebSocket, conversation_id: str) -> None:
    await websocket.accept()

    async with AsyncSessionLocal() as db:
        ticket = await _authenticate_connection(websocket, db, conversation_id)
        if ticket is None:
            return

        conversation = await db.get(Conversation, conversation_id)
        customer = await db.get(Customer, ticket.customer_id)
        application = await _get_owned_conversation_application(db, conversation, customer)
        if application is None:
            await send_error(
                websocket,
                "CONVERSATION_UNAVAILABLE",
                "This conversation is unavailable.",
            )
            return

        form = await get_form_definition(db)
        field_context = index_form_fields(form).get(conversation.field_id)
        if not field_context:
            await send_error(
                websocket,
                "CONVERSATION_UNAVAILABLE",
                "This conversation is unavailable.",
            )
            return

        await websocket.send_json({"type": "ready", "conversation_id": conversation_id})
        await _handle_messages(websocket, db, conversation, application, field_context)


async def _authenticate_connection(
    websocket: WebSocket, db: AsyncSession, conversation_id: str
) -> ConnectionTicket | None:
    try:
        authentication = await websocket.receive_json()
    except (WebSocketDisconnect, ValueError):
        return None

    if not isinstance(authentication, dict):
        await send_error(websocket, "INVALID_TICKET", "A connection ticket is required.")
        return None
    ticket_value = authentication.get("ticket")
    if authentication.get("type") != "authenticate" or not isinstance(ticket_value, str):
        await send_error(websocket, "INVALID_TICKET", "A connection ticket is required.")
        return None

    now = datetime.now(timezone.utc)
    ticket = await db.get(ConnectionTicket, ticket_value)
    if (
        not ticket
        or ticket.conversation_id != conversation_id
        or ticket.consumed
        or ticket.expires_at <= now
    ):
        await send_error(websocket, "INVALID_TICKET", "The ticket is invalid or expired.")
        return None

    result = await db.execute(
        update(ConnectionTicket)
        .where(
            ConnectionTicket.id == ticket_value,
            ConnectionTicket.conversation_id == conversation_id,
            ConnectionTicket.consumed.is_(False),
            ConnectionTicket.expires_at > now,
        )
        .values(consumed=True)
    )
    await db.commit()
    if result.rowcount != 1:
        await send_error(websocket, "INVALID_TICKET", "The ticket is invalid or expired.")
        return None
    return ticket


async def _get_owned_conversation_application(
    db: AsyncSession, conversation: Conversation | None, customer: Customer | None
) -> Application | None:
    if not conversation or not customer or conversation.customer_id != customer.id:
        return None
    application = await db.get(Application, conversation.application_id)
    if not application or application.customer_id != customer.id:
        return None
    return application


async def _handle_messages(
    websocket: WebSocket,
    db: AsyncSession,
    conversation: Conversation,
    application: Application,
    field_context: tuple[dict, dict, dict],
) -> None:
    stage, _section, field = field_context
    while True:
        try:
            payload = await websocket.receive_json()
        except WebSocketDisconnect:
            return
        except ValueError:
            await send_error(websocket, "INVALID_MESSAGE", "Message must be valid JSON.")
            continue

        if not isinstance(payload, dict):
            await send_error(websocket, "INVALID_MESSAGE", "Send a user_message event.")
            continue
        user_message = payload.get("text")
        if payload.get("type") != "user_message" or not isinstance(user_message, str):
            await send_error(websocket, "INVALID_MESSAGE", "Send a non-empty user_message.")
            continue
        user_message = user_message.strip()[:8000]
        if not user_message:
            await send_error(websocket, "INVALID_MESSAGE", "Send a non-empty user_message.")
            continue

        client_message_id = str(payload.get("message_id") or uuid4())
        db.add(
            Message(
                id=str(uuid4()),
                conversation_id=conversation.id,
                role="user",
                content=user_message,
            )
        )
        await db.commit()

        request = await build_agent_request(
            db, conversation, application, stage, field, user_message
        )
        await _stream_assistant_response(
            websocket, db, conversation, client_message_id, request
        )


async def _stream_assistant_response(
    websocket: WebSocket,
    db: AsyncSession,
    conversation: Conversation,
    client_message_id: str,
    request: AgentRequest,
) -> None:
    response_parts: list[str] = []
    sources: list[dict] = []
    needs_human = False

    try:
        async for event in stream_agent(request):
            if event.type == "token":
                response_parts.append(event.text)
                await websocket.send_json(
                    {
                        "type": "assistant_token",
                        "message_id": client_message_id,
                        "delta": event.text,
                    }
                )
            elif event.type == "source":
                _add_source(sources, event.source_id, event.title)
            elif event.type == "needs_human":
                needs_human = True
                response_parts = [event.text]
                await websocket.send_json(
                    {
                        "type": "assistant_needs_human",
                        "message_id": client_message_id,
                        "text": event.text,
                        "reason_code": event.reason_code
                        or "INSUFFICIENT_APPROVED_INFORMATION",
                    }
                )
            elif event.type == "error":
                response_parts = []
                await send_error(
                    websocket,
                    event.code or "AGENT_ERROR",
                    event.message or "The assistant could not complete this response.",
                )
                break

        if response_parts:
            db.add(
                Message(
                    id=str(uuid4()),
                    conversation_id=conversation.id,
                    role="assistant",
                    content="".join(response_parts),
                    sources=sources,
                )
            )
            await db.commit()
            if not needs_human:
                await websocket.send_json(
                    {
                        "type": "assistant_complete",
                        "message_id": client_message_id,
                        "sources": sources,
                    }
                )
    except Exception:
        await db.rollback()
        await send_error(
            websocket,
            "AGENT_ERROR",
            "The assistant could not complete this response. Please try again.",
        )


def _add_source(sources: list[dict], source_id: str, title: str) -> None:
    if not any(source["source_id"] == source_id for source in sources):
        sources.append({"source_id": source_id, "title": title})
