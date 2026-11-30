"""Reusable application, form, and conversation lookups."""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import Application, Conversation, FormDefinition, Message


async def get_owned_application(
    db: AsyncSession, customer_id: str, application_id: str
) -> Application:
    application = await db.get(Application, application_id)
    if not application or application.customer_id != customer_id:
        raise HTTPException(404, "Application not found")
    return application


async def get_form_definition(db: AsyncSession) -> dict | None:
    form = await db.scalar(
        select(FormDefinition).order_by(FormDefinition.version.desc())
    )
    return form.content if form else None


def index_form_fields(form: dict | None) -> dict[str, tuple[dict, dict, dict]]:
    """Map field IDs to their stage, section, and field definitions."""
    form = form or {}
    stages = {stage["id"]: stage for stage in form.get("stages", [])}
    sections = {section["id"]: section for section in form.get("sections", [])}

    for stage in form.get("stages", []):
        for section in stage.get("sections", []):
            sections[section["id"]] = section

    result = {}
    for field in form.get("fields", []):
        stage = stages.get(field.get("stage_id"), {})
        section = sections.get(field.get("section_id"), {})
        result[field["id"]] = (stage, section, field)

    # Also support the optional nested stage/section representation.
    for stage in form.get("stages", []):
        for section in stage.get("sections", []):
            for field in section.get("fields", []):
                result[field["id"]] = (stage, section, field)

    return result


async def list_conversation_messages(
    db: AsyncSession, conversation_id: str
) -> list[dict]:
    messages = await db.scalars(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    return [
        {
            "message_id": message.id,
            "role": message.role,
            "text": message.content,
            "sources": message.sources,
        }
        for message in messages
    ]
