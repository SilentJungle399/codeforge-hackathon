"""Build minimized agent context from app storage and the JSON pack."""

from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .agent import AgentRequest
from .company_data import get_company_data
from .models import Answer, Application, Conversation, Message


async def build_agent_request(
    db: AsyncSession,
    conversation: Conversation,
    application: Application,
    stage: dict,
    field: dict,
    user_message: str,
) -> AgentRequest:
    answers = await db.scalars(
        select(Answer).where(Answer.application_id == application.id)
    )
    answer_values = {answer.field_id: answer.value for answer in answers}
    relevant_answer_ids = field.get("relevant_answer_field_ids", [])
    relevant_customer_context = {
        answer_id: answer_values[answer_id]
        for answer_id in relevant_answer_ids
        if answer_id in answer_values
    }

    grounding_context = _get_grounding_context(
        product_id=application.product_id,
        field_id=conversation.field_id,
        stage_id=stage.get("id"),
    )
    history = await db.scalars(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
    )

    return AgentRequest(
        request_id=str(uuid4()),
        conversation_id=conversation.id,
        product_id=application.product_id,
        stage={
            "id": stage["id"],
            "label": stage.get("label") or stage.get("title") or stage["id"],
        },
        field={
            key: field.get(key)
            for key in ("id", "label", "description", "input_type", "options")
        },
        relevant_customer_context=relevant_customer_context,
        conversation_history=[
            {"role": message.role, "content": message.content} for message in history
        ],
        user_message=user_message,
        grounding_context=grounding_context,
    )


def _get_grounding_context(
    product_id: str | None, field_id: str, stage_id: str | None
) -> list[dict]:
    data = get_company_data()
    context = []
    for record in data["knowledge"]:
        if record.get("status") != "approved":
            continue
        if record["applicable_product_ids"] and product_id not in record["applicable_product_ids"]:
            continue
        if record["applicable_field_ids"] and field_id not in record["applicable_field_ids"]:
            continue
        if record["applicable_stage_ids"] and stage_id not in record["applicable_stage_ids"]:
            continue
        context.append(
            {
                "record_id": record["id"],
                "title": record["title"],
                "content": record["content"],
                "source_ids": record["source_ids"],
            }
        )

    product = data["products"].get(product_id) if product_id else None
    if product and product.get("status") == "approved":
        context.append(
            {
                "record_id": product["id"],
                "title": product.get("name", product["id"]),
                "content": str(product),
                "source_ids": product.get("source_ids", []),
            }
        )
    return context
