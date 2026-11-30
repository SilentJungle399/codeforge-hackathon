"""PostgreSQL integration tests; set TEST_DATABASE_URL to a dedicated test database."""

import asyncio
import json
import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.db import Base, get_db
from app.import_pack import validate_pack
from app.main import app
from app.models import FormDefinition, KnowledgeRecord, ProductRecord

FORM = {
    "form_id": "demo-form",
    "form_version": "1",
    "product_type": "health_insurance",
    "product_id": "demo-product",
    "stages": [{"id": "coverage", "title": "Coverage", "order": 1}],
    "fields": [
        {
            "id": field_id,
            "stage_id": "coverage",
            "section_id": "coverage",
            "label": field_id,
            "description": "Demo field",
            "input_type": "text",
            "options": [],
            "required": True,
            "assistance_enabled": True,
        }
        for field_id in ("sum_insured", "policy_type")
    ],
}


@pytest.fixture
def client(monkeypatch):
    database_url = os.environ.get("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to a dedicated PostgreSQL test database")

    async def create_test_database():
        admin_engine = create_async_engine(
            database_url,
            pool_pre_ping=True,
            poolclass=NullPool,
        )
        schema = "api_test_" + uuid.uuid4().hex
        async with admin_engine.begin() as connection:
            await connection.execute(text(f'CREATE SCHEMA "{schema}"'))

        scoped_engine = admin_engine.execution_options(
            schema_translate_map={None: schema}
        )
        async with scoped_engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        session_factory = async_sessionmaker(
            scoped_engine,
            expire_on_commit=False,
        )
        return admin_engine, scoped_engine, schema, session_factory

    admin_engine, scoped_engine, schema, session_factory = asyncio.run(
        create_test_database()
    )

    async def override_database():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_database
    import app.websocket as websocket_module

    monkeypatch.setattr(websocket_module, "AsyncSessionLocal", session_factory)

    async def seed_test_data():
        async with session_factory.begin() as session:
            session.add(FormDefinition(id="demo-form", version="1", content=FORM))
            session.add(
                ProductRecord(
                    id="demo-product",
                    content={
                        "id": "demo-product",
                        "name": "Synthetic demo product",
                        "status": "approved",
                    },
                )
            )
            for status, content in (
                ("approved", "Approved explanation."),
                ("draft", "Must not be used."),
            ):
                session.add(
                    KnowledgeRecord(
                        id=status,
                        title=status,
                        content=content,
                        content_type="field_explanation",
                        status=status,
                        applicable_product_ids=["demo-product"],
                        applicable_field_ids=["sum_insured"],
                        applicable_stage_ids=["coverage"],
                        source_ids=["source-1"] if status == "approved" else [],
                        version="1",
                    )
                )

    asyncio.run(seed_test_data())

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()

        async def drop_test_database():
            async with scoped_engine.begin() as connection:
                await connection.run_sync(Base.metadata.drop_all)
            async with admin_engine.begin() as connection:
                await connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
            await admin_engine.dispose()

        asyncio.run(drop_test_database())


def register(client: TestClient, email: str) -> str:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "synthetic-password",
            "full_name": "Demo",
        },
    )
    assert response.status_code == 201
    return response.json()["access_token"]


def test_ownership_and_answer_persistence(client: TestClient) -> None:
    first_token = register(client, "a@example.com")
    second_token = register(client, "b@example.com")
    headers = {"Authorization": f"Bearer {first_token}"}

    application_response = client.post(
        "/api/v1/applications", headers=headers, json={}
    )
    application_id = application_response.json()["application_id"]
    other_headers = {"Authorization": f"Bearer {second_token}"}
    assert (
        client.get(
            f"/api/v1/applications/{application_id}", headers=other_headers
        ).status_code
        == 404
    )

    saved = client.patch(
        f"/api/v1/applications/{application_id}/answers",
        headers=headers,
        json={"answers": {"sum_insured": "customer choice"}},
    )
    assert saved.status_code == 200
    application = client.get(
        f"/api/v1/applications/{application_id}", headers=headers
    ).json()
    assert application["answers"]["sum_insured"] == "customer choice"


def test_field_isolation_ticket_and_websocket_persistence(client: TestClient) -> None:
    token = register(client, "c@example.com")
    headers = {"Authorization": f"Bearer {token}"}
    application_id = client.post(
        "/api/v1/applications", headers=headers, json={}
    ).json()["application_id"]

    first = client.post(
        f"/api/v1/applications/{application_id}/fields/sum_insured/conversation",
        headers=headers,
    ).json()
    other = client.post(
        f"/api/v1/applications/{application_id}/fields/policy_type/conversation",
        headers=headers,
    ).json()
    resumed = client.post(
        f"/api/v1/applications/{application_id}/fields/sum_insured/conversation",
        headers=headers,
    ).json()
    assert first["conversation_id"] == resumed["conversation_id"]
    assert first["conversation_id"] != other["conversation_id"]

    with client.websocket_connect(first["websocket_path"]) as websocket:
        websocket.send_json(
            {"type": "authenticate", "ticket": first["connection_ticket"]}
        )
        assert websocket.receive_json()["type"] == "ready"
        websocket.send_json(
            {
                "type": "user_message",
                "message_id": str(uuid.uuid4()),
                "text": "Explain this field",
            }
        )

        events = []
        while True:
            event = websocket.receive_json()
            events.append(event)
            if event["type"] in {"assistant_complete", "assistant_needs_human"}:
                break

        assert events[-1]["sources"][0]["source_id"] == "source-1"
        assert all("Must not be used." not in event.get("delta", "") for event in events)

    with client.websocket_connect(first["websocket_path"]) as websocket:
        websocket.send_json(
            {"type": "authenticate", "ticket": first["connection_ticket"]}
        )
        assert websocket.receive_json()["code"] == "INVALID_TICKET"

    messages = client.get(
        f"/api/v1/conversations/{first['conversation_id']}/messages",
        headers=headers,
    ).json()["messages"]
    assert [message["role"] for message in messages] == ["user", "assistant"]


def test_pack_validation_keeps_drafts_ineligible_for_grounding(tmp_path) -> None:
    files = {
        "company.json": {"id": "demo-company", "is_demo": True},
        "forms/form.json": {
            "form_id": "form",
            "form_version": "1",
            "stages": [{"id": "stage"}],
            "fields": [
                {
                    "id": field_id,
                    "stage_id": "stage",
                    "section_id": "section",
                    "label": field_id,
                    "description": "Demo",
                    "input_type": "text",
                    "options": [],
                    "required": True,
                    "assistance_enabled": True,
                }
                for field_id in (
                    "policy_type",
                    "sum_insured",
                    "policy_period",
                    "relationship_to_proposer",
                    "occupation",
                    "height_weight",
                    "pre_existing_conditions",
                    "previous_illnesses_treatments",
                    "previous_health_insurance",
                )
            ],
        },
        "products/product.json": {
            "id": "product",
            "product_type": "health_insurance",
            "is_synthetic": True,
        },
        "knowledge/records.json": [
            {
                "id": status,
                "title": status,
                "content": "demo",
                "content_type": "faq",
                "status": status,
                "applicable_product_ids": [],
                "applicable_field_ids": [],
                "applicable_stage_ids": [],
                "source_ids": ["source"],
                "version": "1",
            }
            for status in ("approved", "draft")
        ],
        "sources.json": [
            {
                "id": "source",
                "title": "Synthetic demo source",
                "provenance_type": "synthetic_demo_data",
            }
        ],
    }
    for name, value in files.items():
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value), encoding="utf-8")

    manifest = {
        "schema_version": "1.0",
        "data_version": "1",
        "product_type": "health_insurance",
        "files": [
            "company.json",
            "forms/form.json",
            "products/product.json",
            "knowledge/records.json",
            "sources.json",
        ],
    }
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    imported = validate_pack(tmp_path)
    assert {record["status"] for record in imported[4]} == {"approved", "draft"}
