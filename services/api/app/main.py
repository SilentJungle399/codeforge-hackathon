"""FastAPI application and HTTP route definitions."""

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import secrets

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .config import settings
from .db import engine, get_db
from .errors import register_error_handlers
from .helpers import (
    get_form_definition,
    get_owned_application,
    index_form_fields,
    list_conversation_messages,
)
from .company_data import get_company_data
from .models import (
    Answer,
    Application,
    ConnectionTicket,
    Conversation,
    Customer,
)
from .schemas import AnswersBody, ApplicationBody, LoginBody, RegisterBody
from .security import (
    current_customer,
    hash_password,
    issue_token,
    new_id,
    verify_password,
)
from .websocket import router as websocket_router

@asynccontextmanager
async def lifespan(_app: FastAPI):
    try:
        # Fail early if the authoritative JSON pack is missing or invalid.
        get_company_data()
        yield
    finally:
        await engine.dispose()


app = FastAPI(
    title="Health Insurance Onboarding API",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip().rstrip("/") for origin in settings.web_origin.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)
app.include_router(websocket_router)


def _authentication_response(customer: Customer) -> dict:
    return {
        "access_token": issue_token(customer.id),
        "token_type": "bearer",
        "customer": {
            "id": customer.id,
            "email": customer.email,
            "full_name": customer.full_name,
        },
    }


def _application_response(application: Application) -> dict:
    return {
        "application_id": application.id,
        "product_id": application.product_id,
        "status": application.status,
        "current_stage_id": application.current_stage_id,
        "progress": application.progress,
    }


def _get_approved_product(product_id: str) -> dict | None:
    product = get_company_data()["products"].get(product_id)
    if (
        product
        and product.get("status") == "approved"
        and product.get("product_type") == "health_insurance"
    ):
        return product
    return None


@app.post("/api/v1/auth/register", status_code=201)
async def register(
    body: RegisterBody,
    db: AsyncSession = Depends(get_db),
) -> dict:
    email = body.email.lower()
    existing = await db.scalar(select(Customer).where(Customer.email == email))
    if existing:
        raise HTTPException(409, "An account with this email already exists")

    customer = Customer(
        id=new_id(),
        email=email,
        full_name=body.full_name,
        password_hash=await run_in_threadpool(hash_password, body.password),
    )
    db.add(customer)
    await db.commit()
    await db.refresh(customer)
    return _authentication_response(customer)


@app.post("/api/v1/auth/login")
async def login(
    body: LoginBody,
    db: AsyncSession = Depends(get_db),
) -> dict:
    customer = await db.scalar(
        select(Customer).where(Customer.email == body.email.lower())
    )
    password_matches = customer and await run_in_threadpool(
        verify_password, body.password, customer.password_hash
    )
    if not password_matches:
        raise HTTPException(401, "Email or password is incorrect")
    return _authentication_response(customer)


@app.get("/api/v1/auth/me")
async def get_current_identity(
    customer: Customer = Depends(current_customer),
) -> dict:
    return {
        "id": customer.id,
        "email": customer.email,
        "full_name": customer.full_name,
    }


@app.get("/api/v1/products")
async def list_products(
    _customer: Customer = Depends(current_customer),
) -> dict:
    """Return approved health-insurance products from the JSON data pack."""
    return {
        "products": [
            product
            for product in get_company_data()["products"].values()
            if product.get("status") == "approved"
            and product.get("product_type") == "health_insurance"
        ]
    }


@app.post("/api/v1/applications", status_code=201)
async def create_or_open_application(
    body: ApplicationBody,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    if body.application_id:
        application = await get_owned_application(
            db, customer.id, body.application_id
        )
        return _application_response(application)

    form = get_form_definition()
    if not form:
        raise HTTPException(503, "Company-data pack has no form definition")

    product_id = body.product_id or form.get("product_id")
    if body.product_id and not _get_approved_product(body.product_id):
        raise HTTPException(400, "Unknown or unavailable product_id")
    if product_id and not _get_approved_product(product_id):
        raise HTTPException(503, "Configured product is missing from company-data")

    first_stage = (form.get("stages") or [{}])[0].get("id")
    application = Application(
        id=new_id(),
        customer_id=customer.id,
        product_id=product_id,
        current_stage_id=first_stage,
        progress={"completed_stage_ids": []},
    )
    db.add(application)
    await db.commit()
    return _application_response(application)


@app.get("/api/v1/applications/{application_id}")
async def get_application(
    application_id: str,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    result = await db.scalar(
        select(Application)
        .options(selectinload(Application.answers))
        .where(Application.id == application_id)
    )
    if not result or result.customer_id != customer.id:
        raise HTTPException(404, "Application not found")

    return {
        **_application_response(result),
        "answers": {answer.field_id: answer.value for answer in result.answers},
    }


@app.get("/api/v1/applications/{application_id}/form")
async def get_application_form(
    application_id: str,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    await get_owned_application(db, customer.id, application_id)
    form = get_form_definition()
    if not form:
        raise HTTPException(503, "Company-data pack has no form definition")
    return form


@app.patch("/api/v1/applications/{application_id}/answers")
async def save_application_answers(
    application_id: str,
    body: AnswersBody,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    application = await get_owned_application(db, customer.id, application_id)
    form = get_form_definition()
    fields = index_form_fields(form)

    unknown_fields = set(body.answers) - set(fields)
    if unknown_fields:
        raise HTTPException(
            422, f"Unknown field IDs: {', '.join(sorted(unknown_fields))}"
        )

    for field_id, value in body.answers.items():
        _validate_answer_option(field_id, value, fields[field_id][2])
        answer = await db.scalar(
            select(Answer).where(
                Answer.application_id == application_id,
                Answer.field_id == field_id,
            )
        )
        if answer:
            answer.value = value
        else:
            db.add(
                Answer(
                    id=new_id(),
                    application_id=application_id,
                    field_id=field_id,
                    value=value,
                )
            )

    stage_ids = {stage.get("id") for stage in (form or {}).get("stages", [])}
    if body.current_stage_id is not None:
        if body.current_stage_id not in stage_ids:
            raise HTTPException(422, "Unknown current_stage_id")
        application.current_stage_id = body.current_stage_id

    if body.completed_stage_ids is not None:
        if set(body.completed_stage_ids) - stage_ids:
            raise HTTPException(422, "Unknown completed stage ID")
        application.progress = {
            **(application.progress or {}),
            "completed_stage_ids": list(dict.fromkeys(body.completed_stage_ids)),
        }

    application.updated_at = datetime.now(timezone.utc)
    await db.commit()
    return {
        "application_id": application_id,
        "saved_field_ids": list(body.answers),
        "current_stage_id": application.current_stage_id,
    }


def _validate_answer_option(field_id: str, value: object, field: dict) -> None:
    if field.get("input_type") not in {"select", "radio"} or not field.get("options"):
        return

    allowed = {
        option.get("value") if isinstance(option, dict) else option
        for option in field["options"]
    }
    if value not in allowed:
        raise HTTPException(422, f"Invalid option for field {field_id}")


@app.post(
    "/api/v1/applications/{application_id}/fields/{field_id}/conversation"
)
async def open_field_conversation(
    application_id: str,
    field_id: str,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    await get_owned_application(db, customer.id, application_id)
    field_context = index_form_fields(get_form_definition()).get(field_id)
    if not field_context or not field_context[2].get("assistance_enabled"):
        raise HTTPException(404, "Assisted field not found")

    conversation = await db.scalar(
        select(Conversation).where(
            Conversation.application_id == application_id,
            Conversation.field_id == field_id,
        )
    )
    if not conversation:
        conversation = Conversation(
            id=new_id(),
            application_id=application_id,
            customer_id=customer.id,
            field_id=field_id,
        )
        db.add(conversation)
        await db.flush()

    ticket = secrets.token_urlsafe(32)
    db.add(
        ConnectionTicket(
            id=ticket,
            conversation_id=conversation.id,
            customer_id=customer.id,
            expires_at=datetime.now(timezone.utc)
            + timedelta(seconds=settings.connection_ticket_ttl_seconds),
        )
    )
    await db.commit()
    await db.refresh(conversation)

    return {
        "conversation_id": conversation.id,
        "field_id": field_id,
        "websocket_path": f"/api/v1/conversations/{conversation.id}/stream",
        "connection_ticket": ticket,
        "messages": await list_conversation_messages(db, conversation.id),
    }


@app.get("/api/v1/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    customer: Customer = Depends(current_customer),
) -> dict:
    conversation = await db.get(Conversation, conversation_id)
    if not conversation or conversation.customer_id != customer.id:
        raise HTTPException(404, "Conversation not found")

    return {
        "conversation_id": conversation.id,
        "field_id": conversation.field_id,
        "messages": await list_conversation_messages(db, conversation.id),
    }


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
