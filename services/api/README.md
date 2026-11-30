# FastAPI backend

## Requirements and setup

Python 3.11+ and PostgreSQL 14+ are recommended. From this directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `services/api/.env` with your PostgreSQL username, password, host, port and database name. Use the `postgresql+asyncpg://` URL scheme. `config.py` loads that file by its path, so these commands work from this directory. Environment variables already set by your shell or deployment override `.env`. PostgreSQL is the only supported database; HTTP and WebSocket database access use SQLAlchemy's asynchronous engine and `asyncpg`. Generate a unique `AUTH_SECRET`; do not commit `.env`.

## Migrations, import and run

Run these commands from `services/api` after setting `DATABASE_URL` in `.env`:

```powershell
# Create every table from the committed migrations.
alembic upgrade head

# Import the company's form, product, knowledge, and source records.
python -m app.import_pack ..\..\company-data

# Start the API.
uvicorn app.main:app --reload
```

When a SQLAlchemy model changes, create and apply a new migration:

```powershell
alembic revision --autogenerate -m "describe the schema change"
# Review the new file under migrations/versions before applying it.
alembic upgrade head
alembic current
```

Autogenerate compares `app.models` with the connected PostgreSQL schema. Always review generated operations before applying them. Do not edit an already-applied migration; add a new revision for later changes. `alembic upgrade head` is safe to rerun and applies only revisions not already recorded.

The repository currently has no `company-data/` pack. The importer deliberately exits with a validation error until the company-data workstream supplies it; the API will not fabricate form or product facts. `python -m app.import_pack <pack-directory>` validates schema version `1.0`, manifest file paths, required form/knowledge fields and knowledge source references. Draft entries are stored with their status but retrieval queries only `approved` records.

Interactive OpenAPI is available at `/docs`; health is `/health`.

## Authentication and privacy decisions

HTTP authentication uses a short-lived HMAC-signed bearer token and PBKDF2-SHA256 password hashes. This is an isolated prototype mechanism, not a production identity provider. Applications, answers, forms and conversations are ownership checked. Cross-owner reads return 404. WebSocket tickets are random, expire after 60 seconds by default, are stored server side and consumed once. Ticket values are never put in URLs. The database contains synthetic demo data only. The WebSocket path retrieves only explicitly linked `relevant_answer_field_ids` from the active field definition; it does not forward the full profile. Chat contents and answers are not logged by this service.

## Agent and retrieval

`app.agent.stream_agent` is the deterministic standalone stub implementing the shared async event interface. It returns needs-human when no approved relevant knowledge is available. Replace it with the adapter to `packages/ai_agent` when that package exists; do not add general-memory answering as a fallback. Retrieval currently filters exact product, field and stage applicability, with empty applicability meaning global. This small provider function can be replaced without changing HTTP or WebSocket contracts.

## API and WebSocket examples

See [`../../contracts/http-api.md`](../../contracts/http-api.md) and [`../../contracts/websocket-protocol.md`](../../contracts/websocket-protocol.md). Runtime OpenAPI is generated from FastAPI.

## Tests

```powershell
pytest
```

Set `$env:TEST_DATABASE_URL` to a dedicated PostgreSQL test database using the `postgresql+asyncpg://` scheme before running pytest. Integration tests create and drop a uniquely named schema for isolation; never point them at a shared production database. The pack validator test is database independent. No model credentials are required.
