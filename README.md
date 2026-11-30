# Morrow Health Insurance Onboarding Assistant

A hackathon prototype that helps customers understand health insurance onboarding fields while they complete a multi-step application. It is an assistance layer: customers decide and submit their own answers; it does not make underwriting decisions.

## Architecture

```mermaid
flowchart LR
  U[Customer browser] -->|Next.js UI, HTTP, WebSocket| W[Next.js frontend]
  W -->|REST: auth, applications, form, answers, conversation setup| A[FastAPI]
  W <-->|Ticket-authenticated chat stream| A
  A -->|SQLAlchemy / Alembic| P[(PostgreSQL)]
  D[Versioned company-data JSON pack] -->|load approved form, product, knowledge| A
  A -->|AgentRequest / streamed events| G[Python ai_agent package]
  G -->|OpenAI-compatible API| L[Configured LLM provider]
```

The frontend renders the form configuration supplied by the backend and keeps its current form state while the assistant panel opens or closes. Each assisted field has an isolated conversation. Conversation setup and normal application operations use HTTP; chat uses a short-lived, single-use connection ticket followed by WebSocket streaming. The backend authorizes requests, persists accounts, applications, answers and conversation data, and supplies approved, relevant context to the agent. The agent package is an in-process Python dependency, not a separate public service. The company-data JSON pack is the authoritative source for demo form, product and knowledge content; draft knowledge must not be used for grounding.

When approved context cannot support an answer, the assistant should abstain and offer a human-assistance placeholder. That button does not create a support case in this prototype. Demo company and product data are synthetic; see [`company-data/README.md`](company-data/README.md).

## Repository map

| Path | Responsibility |
|---|---|
| `next-frontend-app/` | Next.js onboarding/auth UI, dynamic form, field-specific chat, HTTP and WebSocket clients |
| `services/api/` | FastAPI routes, auth/security, PostgreSQL models and migrations, data-pack loading, agent integration |
| `packages/ai_agent/` | Reusable Python agent policy, prompts, compatible LLM client and streamed events |
| `company-data/` | Versioned form, synthetic product, approved knowledge and source provenance |
| `contracts/` | HTTP, WebSocket, agent and data-pack integration contracts |
| `docs/` | Product specification, workstream notes, design and deployment guidance |
| `docker-compose.yml` | Local/container deployment for API and frontend |

## Run locally

Requirements: Docker Compose, PostgreSQL, and an OpenAI-compatible model endpoint if you want live assistant responses.

1. Copy `.env.example` to `.env` and set `DATABASE_URL` and `AUTH_SECRET`. Configure `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL` for your provider as needed.
2. Start both app services from the repository root:

   ```bash
   docker compose up --build
   ```

3. Open the frontend at [http://localhost:3000](http://localhost:3000). The API is available at [http://localhost:8000](http://localhost:8000); interactive API docs are at `/docs`.

For a frontend-only mock demo, run the commands in [`next-frontend-app/README.md`](next-frontend-app/README.md) and set `NEXT_PUBLIC_USE_MOCKS=true`. To run services outside Compose, see the component READMEs and `.env.example` files. Deployment to Dokploy is documented in [`docs/dokploy.md`](docs/dokploy.md).

## Configuration

Root Compose configuration supports `DATABASE_URL`, `AUTH_SECRET`, `API_BASE_URL`, `WEB_ORIGIN`, `NEXT_PUBLIC_API_BASE_URL`, `APP_ENV`, `AUTH_TOKEN_TTL_MINUTES`, `CONNECTION_TICKET_TTL_SECONDS`, `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`, and `LLM_TIMEOUT_SECONDS`. `NEXT_PUBLIC_API_BASE_URL` is embedded in the frontend at build time and must point to a browser-reachable API origin in deployment. Keep provider credentials server-side.

## Contracts and scope

The integration source of truth is [`docs/PROJECT-SPEC.md`](docs/PROJECT-SPEC.md), with route/event details in [`contracts/http-api.md`](contracts/http-api.md), [`contracts/websocket-protocol.md`](contracts/websocket-protocol.md), and [`contracts/agent-interface.md`](contracts/agent-interface.md). The prototype does not integrate with real insurers, perform underwriting, verify documents, provide medical advice, or operate a human-support workflow. Do not use it with real customer data or as a production insurance service.

Component-specific setup, commands, and limitations:

- [Frontend](next-frontend-app/README.md)
- [API](services/api/README.md)
- [AI agent](packages/ai_agent/README.md)
- [Company data pack](company-data/README.md)
