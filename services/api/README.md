# FastAPI backend

## Requirements and setup

Python 3.11+ and PostgreSQL 14+ are recommended. From this directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `services/api/.env` with your PostgreSQL username, password, host, port and database name. Use the `postgresql+asyncpg://` URL scheme. `WEB_ORIGIN` accepts a comma-separated list of exact frontend origins; the example includes `localhost:3000` and `127.0.0.1:3000` for local development. `config.py` loads that file by its path, so these commands work from this directory. Environment variables already set by your shell or deployment override `.env`. PostgreSQL is the only supported database; HTTP and WebSocket database access use SQLAlchemy's asynchronous engine and `asyncpg`. Generate a unique `AUTH_SECRET`; do not commit `.env`.

## Migrations and run

Run these commands from `services/api` after setting `DATABASE_URL` in `.env`:

```powershell
# Create every table from the committed migrations.
alembic upgrade head

# Start the API. It reads the repository's company-data/ JSON files directly.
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

The backend reads the form, products, knowledge, and source records directly from the repository `company-data/` JSON files and caches them for the process lifetime. It does not load company data from PostgreSQL or require a pack import. The API still uses PostgreSQL for customer accounts, applications, answers, and conversations, so apply the operational database migrations before starting it. The pack directory is resolved from the backend source location, independent of the current working directory.

The authenticated `GET /api/v1/products` endpoint returns approved health-insurance products from those JSON files. The form endpoint returns the pack's form definition; neither source is duplicated in frontend constants.

Interactive OpenAPI is available at `/docs`; health is `/health`.

## Authentication and privacy decisions

HTTP authentication uses a short-lived HMAC-signed bearer token and PBKDF2-SHA256 password hashes. This is an isolated prototype mechanism, not a production identity provider. Applications, answers, forms and conversations are ownership checked. Cross-owner reads return 404. WebSocket tickets are random, expire after 60 seconds by default, are stored server side and consumed once. Ticket values are never put in URLs. The database contains synthetic demo data only. The WebSocket path retrieves only explicitly linked `relevant_answer_field_ids` from the active field definition; it does not forward the full profile. Chat contents and answers are not logged by this service.

## Agent and retrieval

`app.agent.stream_agent` adapts the importable `packages/ai_agent` package to the backend's WebSocket relay. The package receives the trusted request assembled from the active field, same-field history, minimal linked customer answers, and approved retrieved records. Its OpenAI-compatible endpoint is configured through the API's `LLM_*` environment settings; the browser never receives provider credentials. Missing approved grounding and policy-boundary requests fail closed as `needs_human`. Retrieval filters exact product, field and stage applicability, with empty applicability meaning global.

## API and WebSocket examples

See [`../../contracts/http-api.md`](../../contracts/http-api.md) and [`../../contracts/websocket-protocol.md`](../../contracts/websocket-protocol.md). Runtime OpenAPI is generated from FastAPI.

## Tests

```powershell
pytest
```

Set `$env:TEST_DATABASE_URL` to a dedicated PostgreSQL test database using the `postgresql+asyncpg://` scheme before running pytest. Integration tests create and drop a uniquely named schema for isolation; never point them at a shared production database. The pack validator test is database independent. No model credentials are required.
