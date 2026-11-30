# Worker 2 Task Spec — Backend (FastAPI + PostgreSQL)

Read `PROJECT-SPEC.md` first. It is the source of truth for scope and contracts.

## Goal

Build the authoritative API and persistence layer for the health insurance onboarding prototype. FastAPI is the integration point between the Next.js frontend, PostgreSQL, the AI agent package and the company-data pack.

## Owned directory

```text
services/api/
```

You own backend APIs, database models/migrations, application persistence, form/knowledge data loading and browser-facing WebSocket orchestration. Do not build the frontend, author insurance knowledge or own the model prompt logic.

## Required functionality

### 1. Customer and application APIs

Implement the shared HTTP routes in `PROJECT-SPEC.md`, Section 7.2:

- Registration, login and authenticated customer identity.
- Create/open a health insurance application.
- Retrieve application progress.
- Retrieve the form definition for the application.
- Save customer answers and progress.
- Create/resume a field-specific assistant conversation through HTTP.
- Retrieve stored messages for a conversation.

The authentication mechanism is not selected in the design. Choose a practical prototype implementation, document it, and keep its interface isolated. Verify that a customer can only access their own applications, answers and conversations.

### 2. PostgreSQL persistence

Own migrations and models. Persist the logical data categories in Section 8 of `PROJECT-SPEC.md`:

- Customer accounts/registration data.
- Applications and progress.
- Form definitions/versions, stages, sections and fields (or a clearly documented equivalent).
- Customer answers.
- Field-specific conversation sessions.
- Conversation messages and source references.
- Product/knowledge records and source metadata imported from the company-data pack.

Use one persistent conversation per `(application_id, field_id)` for the prototype. Reopening the same field resumes its own thread. A different field gets a different conversation.

### 3. Company-data import and retrieval

- Implement a seed/import command for `company-data/`.
- Validate the pack version/schema before importing.
- Import form, product, knowledge and source records into PostgreSQL.
- Ensure draft/unapproved knowledge records cannot be returned as grounding context.
- Implement the backend-owned retrieval/provider function that returns approved knowledge records relevant to the selected product, field and stage.
- The actual retrieval strategy is not predetermined. Keep it behind a small service interface so it can be changed without modifying the API or agent contract.
- If no approved relevant records are found, the system must not let the model answer from general memory with product-specific facts; return the agent's needs-human path.

### 4. Conversation and WebSocket orchestration

- Create/resume conversations through HTTP as described in Section 7.2.
- Return `conversation_id`, `field_id`, `websocket_path`, a short-lived single-use `connection_ticket`, and stored messages.
- Implement the WebSocket path and event protocol from Section 7.3.
- Validate the ticket and bind it to the authorised conversation/customer.
- Persist customer messages.
- Load trusted field/product/customer context from PostgreSQL; do not trust client-submitted field definitions or knowledge content.
- Pass the shared `AgentRequest` to the AI package.
- Translate AI package events into browser WebSocket events.
- Persist the completed assistant message and its source references.
- Handle agent errors, disconnects and invalid messages without leaving the conversation in a silently broken state.

The backend owns the browser-facing WebSocket. The AI agent package does not.

### 5. Context construction and data minimisation

For each user message construct context containing:

- Current stage.
- Authoritative field label, description, input type and options.
- Selected health insurance product.
- Only previously entered customer information relevant to this field.
- Conversation history for this field only.
- Approved knowledge/product records retrieved from PostgreSQL.

Never pass the whole customer profile by default. Never accept grounding information from the browser.

## Required shared interfaces

- Implement all HTTP paths in `PROJECT-SPEC.md` Section 7.2.
- Implement WebSocket events in Section 7.3.
- Call the AI package using the `AgentRequest`/`AgentEvent` contract in Section 7.4.
- Import data using the data-pack format in Section 7.5.

Publish exact HTTP request/response examples in `contracts/http-api.md` or FastAPI OpenAPI before the frontend integration milestone. Any deviations require updating the shared spec first.

## Independent development

- Start with a stub `Agent` that returns deterministic token/complete or needs-human events.
- Start with a small fixture company-data pack matching the canonical schema.
- Implement DB/API/WebSocket behaviour without waiting for the final model or company-data content.
- Provide a local PostgreSQL setup or documented connection instructions. Do not commit credentials.

## Acceptance checklist

- [ ] FastAPI starts from documented instructions.
- [ ] PostgreSQL migrations apply cleanly.
- [ ] Registration/login and ownership checks work.
- [ ] Application and answer data persist.
- [ ] Form config is served from imported company data.
- [ ] Company-data import validates schema and respects approved/draft status.
- [ ] One conversation is created/resumed per application-field pair.
- [ ] WebSocket connection requires a short-lived ticket.
- [ ] WebSocket relays streamed AI events in the agreed format.
- [ ] Customer and assistant messages/source references persist.
- [ ] Context is constructed server-side and minimised.
- [ ] No LLM secrets or database credentials are exposed to the frontend or committed.
- [ ] Tests cover API ownership, persistence, import validation, field isolation and WebSocket events.
- [ ] `services/api/README.md` includes setup, migrations, seed/import, run and test commands.

## Deliverables

- FastAPI service in `services/api/`.
- PostgreSQL models and migrations.
- HTTP and WebSocket implementation.
- Company-data import/retrieval service.
- Stub-agent integration for standalone testing.
- API examples/OpenAPI and setup/test documentation.
