# Project Specification — Contextual AI Assistance for Health Insurance Onboarding

**Status:** Shared implementation specification  
**Audience:** All four workers and the integrating team  
**Stack:** Next.js, FastAPI, PostgreSQL, provider-independent AI agent using an OpenAI-compatible model API

This is the canonical specification for the shared codebase. Every worker must read it before implementation. The individual task files narrow the responsibilities for each worker; they do not redefine the shared contracts.

---

## 1. Product goal

Build a health insurance onboarding prototype that helps customers understand form fields at the point where questions arise.

The customer completes a multi-step form. Fields that benefit from explanation show a question-mark control. Selecting it opens a small assistant window at the side of the page. The customer can ask what a field means, why the information is requested, what the available options mean, and ask follow-up questions.

The assistant must rely on approved company/product information and curated insurance knowledge. It must not invent information. If it cannot answer reliably from the available approved information, it must explain the limitation and show a human-assistance button. The button's actual workflow is not part of the current implementation scope.

The project is an assistance layer, not an underwriting automation system. The customer remains responsible for the answers they submit.

## 2. Confirmed decisions and boundaries

### 2.1 Confirmed product decisions

- **Domain:** Health insurance onboarding only. Motor and term-life insurance are outside the prototype scope.
- **Form:** Multi-step; related fields are grouped into sections on each page.
- **Assistant placement:** A small side window/panel within the form page.
- **Entry point:** A question-mark control on fields where assistance is relevant. Very obvious fields may be left without one.
- **Form state:** Opening or closing the assistant must not reset or discard the current form state.
- **Availability:** The frontend and assistant architecture must support assisted fields throughout the customer-facing onboarding stages. Which fields are assisted is driven by form configuration.
- **Conversation isolation:** Every assisted field has its own conversation. Conversation context from one field must not be transferred to another field.
- **Account:** Customer registration and login are included during personal-data acquisition. The exact authentication mechanism is not selected in this specification.
- **Frontend:** Next.js.
- **Backend:** FastAPI.
- **Database:** PostgreSQL.
- **Regular application communication:** HTTP API.
- **Assistant communication:** The conversation is created through HTTP, then assistant messages and streamed response chunks travel through WebSocket.
- **Model integration:** OpenAI-compatible API endpoints. Candidate model options are Google Gemini or a locally hosted Qwen 3.5 4B. The actual provider/model is not selected.
- **Knowledge:** Curated knowledge and product information will be authored separately by the company-data worker. The agent must not use unsupported claims as facts.

### 2.2 In-scope assistant behaviours

The assistant may:

1. Explain the meaning of a field.
2. Explain why a field/question is included.
3. Explain options actually present in the active form/product data.
4. Answer follow-up questions within the active field's conversation.

The assistant must not:

- Make underwriting or eligibility decisions.
- Provide medical diagnoses or treatment advice.
- Invent benefits, coverage, exclusions, limits, waiting periods or policy conditions.
- Present uncertain or unsupported content as confirmed product/policy information.
- silently fill, edit or submit form answers.
- Request unnecessary sensitive personal information.
- Answer requests outside the health-insurance-onboarding assistance use case.

The assistant can explain a question or available options. It cannot choose a medical declaration or complete a customer's answer for them. Any customer answer remains under customer control and requires the customer's explicit action.

### 2.3 Not in current implementation scope

- Motor insurance and term-life insurance.
- Automated underwriting, eligibility decisions or risk scoring.
- Automated document verification or discrepancy detection.
- Human support case creation, assignment, messaging or ticket workflow. Only the human-assistance button/placeholder is in scope.
- Real insurer integrations or real customer data.
- A production-grade deployment/security posture. The team must still implement reasonable prototype safeguards and document limitations.

## 3. Initial demonstration fields

These nine assistance topics are the agreed initial demonstration set. They are examples for the prototype, not a universal insurer form or a claim that all insurers use identical wording/options.

| Agreed label | Stable field ID | Form area | Assistance purpose |
|---|---|---|---|
| Policy type — Individual / Family Floater | `policy_type` | Coverage requirements | Explain the difference between the policy structures represented in the selected demo product. |
| Sum Insured | `sum_insured` | Coverage requirements | Explain the coverage amount using approved product information. |
| Policy period | `policy_period` | Coverage requirements | Explain the duration represented by the selected options. |
| Relationship with proposer | `relationship_to_proposer` | Insured-person details | Explain what relationship the form asks the customer to identify. |
| Occupation | `occupation` | Insured-person details | Explain the requested occupation information and its stated purpose if known. |
| Height and weight | `height_weight` | Insured-person details | Explain why the form requests these measurements; do not make medical assessments. |
| Pre-existing diseases / medical conditions | `pre_existing_conditions` | Medical history / risk questionnaire | Explain the wording and what information the form is asking for. Do not advise the customer how to answer. |
| Previous illnesses, injuries or treatments | `previous_illnesses_treatments` | Medical history / risk questionnaire | Explain the requested history and terms. Do not advise the customer to omit information. |
| Previous health insurance | `previous_health_insurance` | Medical history / risk questionnaire | Explain what prior coverage information the form requests. |

The exact field text, descriptions, input types, option values and validation requirements are **company-data pack content**, not hardcoded assumptions. The company-data worker must define these from the approved demo form/data and document any synthetic content. The frontend must render the returned form configuration rather than independently inventing labels or options.

The form must be configurable for other customer-facing stages (personal details, product selection, coverage requirements, document upload and risk questionnaire). The nine items above are the confirmed initial help topics; they do not prevent additional form fields from being configured later.

## 4. Four-worker architecture and ownership

The four jobs are independent in implementation but meet at stable interfaces.

### 4.1 Frontend — Next.js

Owns:
- Registration/login screens and customer-facing onboarding UI.
- Multi-step form and section layout.
- Form state and validation presentation.
- Question-mark controls on configured assisted fields.
- Small side assistant window and field-specific chat UI.
- HTTP client and WebSocket client.
- Display of assistant sources/limitation states when provided by the API.

Does not own:
- Authoritative customer/application persistence.
- Product facts, insurance knowledge or prompt rules.
- Direct calls to the LLM provider.
- Database access.

### 4.2 Backend — FastAPI

Owns:
- HTTP API, registration/login integration and application lifecycle.
- PostgreSQL models, migrations and persistence.
- Authoritative form/product configuration retrieval.
- Saving customer answers and application progress.
- Creating/resuming field-specific conversations.
- Browser-facing WebSocket endpoint and streamed event relay.
- Building the trusted assistant context from application/form/customer data.
- Loading and retrieving approved company-data records.
- Calling the AI agent package through the shared Python interface.

Does not own:
- Next.js pages/components.
- Prompt content/model policy implementation beyond integration configuration.
- Authoring the factual company/product data pack.

### 4.3 AI agent — Python package

Owns:
- Agent instructions/system prompt and answer policy.
- OpenAI-compatible LLM client/adapter and streamed generation.
- Handling of answerable vs unsupported/out-of-scope questions.
- Formatting agent events and source references according to the shared contract.
- Unit tests for grounding, prohibited behaviour, ambiguity, prompt injection and streaming.

Does not own:
- Browser-facing HTTP or WebSocket server.
- Customer authentication, application APIs or database schema.
- Direct database access.
- Writing or inventing company/product knowledge.
- Modifying application answers or making underwriting decisions.

The backend imports/calls this package. It is not a separate public-facing service in the initial design.

### 4.4 Company data — curated data pack

Owns:
- Fictional/demo company profile data, if needed by the prototype.
- Health insurance demo product information.
- Form stage/section/field definitions for the initial form.
- Curated insurance explanations and field-specific knowledge.
- Source/provenance register, content status and data-pack validation.

Does not own:
- Backend database migrations or runtime API.
- Frontend hardcoded form components.
- Agent prompts or model integration.

The company-data worker delivers versioned files in the agreed data-pack format. The backend worker implements the import/persistence mechanism.

## 5. Monorepo layout

Use one GitHub repository for all four workstreams. The following is the target layout; workers may add internal files but must preserve these ownership boundaries.

```text
repository/
├── README.md
├── PROJECT-SPEC.md
├── tasks/
│   ├── 01-frontend-nextjs.md
│   ├── 02-backend-fastapi.md
│   ├── 03-ai-agent.md
│   └── 04-company-data.md
├── contracts/
│   ├── http-api.md
│   ├── websocket-protocol.md
│   ├── agent-interface.md
│   └── company-data-pack.md
├── apps/
│   └── web/                       # Worker 1: Next.js
├── services/
│   └── api/                       # Worker 2: FastAPI + PostgreSQL
├── packages/
│   └── ai_agent/                  # Worker 3: importable Python package
├── company-data/                  # Worker 4: versioned data pack
│   ├── manifest.json
│   ├── company.json
│   ├── forms/
│   │   └── health-insurance.json
│   ├── products/
│   │   └── health-insurance.json
│   ├── knowledge/
│   │   └── *.json
│   └── sources.json
├── scripts/                       # Integration/seed scripts; backend owns
└── .env.example
```

Do not create a second competing form definition in the frontend. The company-data form pack is the source of form labels/options; the backend serves it to the frontend.

## 6. Canonical runtime flow

1. Customer registers/logs in through the Next.js experience.
2. The frontend creates or opens the customer's health insurance application through FastAPI.
3. The frontend fetches the form configuration and saved answers from FastAPI.
4. The customer moves through pages/sections and edits answers. The frontend preserves its current in-progress state while the assistant window opens/closes; saved answers are sent to FastAPI through HTTP.
5. On a configured field, the customer selects the question-mark control.
6. The frontend requests a conversation over HTTP using the application ID and field ID.
7. FastAPI verifies ownership, loads the authoritative field/product/application context, and creates or returns that field's conversation.
8. FastAPI returns the conversation ID, prior messages for that field if any, and a short-lived WebSocket connection ticket.
9. The frontend connects to the returned WebSocket path and authenticates with the ticket.
10. The customer sends a message through WebSocket.
11. FastAPI persists the user message, gathers only relevant approved knowledge/product records from PostgreSQL, and creates an `AgentRequest`.
12. FastAPI calls the AI agent package. The agent streams typed events back to FastAPI.
13. FastAPI relays those events to the frontend over the same WebSocket and persists the completed assistant message and source references.
14. If the agent cannot answer reliably, the frontend displays the limitation message and the human-assistance button. No support workflow is triggered by the button in this prototype.
15. The customer remains responsible for entering/confirming form answers.

## 7. Shared contracts

These contracts are the integration boundary. Implementations may use different internal structures, but must adapt to these external shapes.

### 7.1 Form configuration contract

The backend returns a form definition loaded from the company-data pack. The frontend renders it; the backend validates/saves answers against it.

Illustrative shape:

```json
{
  "form_id": "health-insurance-onboarding",
  "form_version": "1",
  "product_type": "health_insurance",
  "stages": [
    {"id": "personal_details", "title": "Personal details", "order": 1},
    {"id": "product_selection", "title": "Product selection", "order": 2},
    {"id": "coverage_requirements", "title": "Coverage requirements", "order": 3},
    {"id": "document_upload", "title": "Documents", "order": 4},
    {"id": "risk_questionnaire", "title": "Medical history", "order": 5}
  ],
  "fields": [
    {
      "id": "sum_insured",
      "stage_id": "coverage_requirements",
      "section_id": "coverage",
      "label": "<company-data value>",
      "description": "<company-data value>",
      "input_type": "<supported input type>",
      "options": [],
      "required": true,
      "assistance_enabled": true,
      "help_topic": "sum_insured"
    }
  ]
}
```

`<company-data value>` strings are specification placeholders, not literal UI text. The company-data worker must supply actual approved/synthetic demo content before integration.

Minimum input types the frontend and form pack should support: `text`, `textarea`, `number`, `select`, `radio`, `checkbox`, `date`, and `composite`. `composite` is available for a grouped entry such as height and weight. If the data worker needs another type, it must be agreed with the frontend worker before it is added.

Field records must include stable `id`, `stage_id`, `section_id`, `label`, `description`, `input_type`, `options` (empty array where not applicable), `required`, and `assistance_enabled`. Add only the validation metadata required by the selected demo fields. The nine agreed help topics must use the stable IDs in Section 3.

### 7.2 HTTP API contract

Base path: `/api/v1`.

The paths below are the shared integration contract. Request/response properties not known from the agreed design are explicitly marked TBD and must be completed by the backend worker before the frontend integration milestone.

| Method | Path | Purpose | Owner |
|---|---|---|---|
| `POST` | `/auth/register` | Register a customer during personal-data acquisition. | Backend |
| `POST` | `/auth/login` | Authenticate a customer. | Backend |
| `GET` | `/auth/me` | Return the authenticated customer identity/profile summary. | Backend |
| `POST` | `/applications` | Create/open a health insurance onboarding application. | Backend |
| `GET` | `/applications/{application_id}` | Retrieve application and progress. | Backend |
| `GET` | `/applications/{application_id}/form` | Retrieve form stages, sections and field definitions. | Backend |
| `PATCH` | `/applications/{application_id}/answers` | Save one or more customer answers. | Backend |
| `POST` | `/applications/{application_id}/fields/{field_id}/conversation` | Create or resume the field-specific conversation. | Backend |
| `GET` | `/conversations/{conversation_id}/messages` | Retrieve stored messages for one field conversation. | Backend |

The backend worker must publish exact JSON request/response examples for these routes in `contracts/http-api.md` or generated OpenAPI before declaring the API ready. Do not let the frontend guess payloads.

**Conversation creation response must include at minimum:**

```json
{
  "conversation_id": "<id>",
  "field_id": "sum_insured",
  "websocket_path": "/api/v1/conversations/<id>/stream",
  "connection_ticket": "<short-lived-single-use-ticket>",
  "messages": []
}
```

The authentication/session mechanism for normal HTTP requests is TBD. The conversation ticket is a separate short-lived ticket generated only after an authenticated customer has been authorised for the application/field. Do not put long-lived credentials in a WebSocket URL.

All error responses should use one consistent envelope:

```json
{
  "error": {
    "code": "STABLE_MACHINE_READABLE_CODE",
    "message": "Customer-safe explanation",
    "request_id": "<id>"
  }
}
```

### 7.3 WebSocket protocol contract

Conversation creation is HTTP; live message exchange is WebSocket.

**Path:** `/api/v1/conversations/{conversation_id}/stream`

**Connection sequence:**

1. Frontend opens the returned WebSocket path.
2. Frontend sends the one-time ticket:

```json
{"type": "authenticate", "ticket": "<connection_ticket>"}
```

3. Backend validates the ticket and replies:

```json
{"type": "ready", "conversation_id": "<id>"}
```

4. Frontend sends a customer message:

```json
{
  "type": "user_message",
  "message_id": "<client-generated-uuid>",
  "text": "What does this field mean?"
}
```

5. Backend streams zero or more assistant tokens:

```json
{
  "type": "assistant_token",
  "message_id": "<same-message-id>",
  "delta": "A streamed text fragment"
}
```

6. On successful completion, backend sends:

```json
{
  "type": "assistant_complete",
  "message_id": "<same-message-id>",
  "sources": [
    {"source_id": "<knowledge-record-id>", "title": "<approved source title>"}
  ]
}
```

7. If the assistant cannot answer reliably, backend sends instead:

```json
{
  "type": "assistant_needs_human",
  "message_id": "<same-message-id>",
  "text": "I cannot answer this reliably from the available information.",
  "reason_code": "INSUFFICIENT_APPROVED_INFORMATION"
}
```

8. Errors use:

```json
{
  "type": "error",
  "code": "STABLE_MACHINE_READABLE_CODE",
  "message": "Customer-safe explanation"
}
```

The WebSocket server owns persistence and event ordering. The frontend must not write directly to PostgreSQL. The exact heartbeat, reconnection, cancellation and timeout behaviour is TBD; the prototype must at least show a recoverable connection/error state rather than silently hanging.

### 7.4 AI agent interface contract

The AI agent is a Python package imported by FastAPI. It is not a public browser API and does not open its own WebSocket server.

Backend calls one async streaming function (name can be chosen by the AI worker, but document it in `contracts/agent-interface.md`) with an input equivalent to:

```json
{
  "request_id": "<id>",
  "conversation_id": "<id>",
  "product_id": "<selected-product-id>",
  "stage": {"id": "coverage_requirements", "label": "Coverage requirements"},
  "field": {
    "id": "sum_insured",
    "label": "<authoritative form label>",
    "description": "<authoritative form description>",
    "input_type": "<type>",
    "options": []
  },
  "relevant_customer_context": {},
  "conversation_history": [
    {"role": "user", "content": "Earlier question in this same field thread"},
    {"role": "assistant", "content": "Earlier answer"}
  ],
  "user_message": "What does this mean?",
  "grounding_context": [
    {
      "record_id": "<approved-record-id>",
      "title": "<approved title>",
      "content": "<approved knowledge/product content>",
      "source_ids": ["<source-id>"]
    }
  ]
}
```

Backend must construct this context from trusted records. Do not trust client-supplied labels, descriptions, product facts, customer context or grounding documents. Pass only customer information relevant to the active field; do not send the full customer profile by default.

The package exposes an async iterator yielding one of these typed events:

- `token`: `{ "type": "token", "text": "..." }`
- `source`: `{ "type": "source", "source_id": "...", "title": "..." }`
- `complete`: `{ "type": "complete" }`
- `needs_human`: `{ "type": "needs_human", "text": "...", "reason_code": "..." }`
- `error`: `{ "type": "error", "code": "...", "message": "..." }`

FastAPI maps agent events to the browser WebSocket events in Section 7.3. The backend may use a stub implementation until the AI worker's package is ready.

**Grounding rule:** Only company-data records marked approved may be included in `grounding_context`. If there is no relevant approved content, the backend/agent must fail closed and return `needs_human`; it must not answer from model memory alone with product-specific facts. The agent must also refuse/redirect unsupported medical, underwriting, answer-modification and out-of-scope requests.

### 7.5 Company data-pack contract

Worker 4 creates a versioned file-based pack. Backend imports it into PostgreSQL. Agent receives approved retrieved records through `grounding_context`.

Required structure:

```text
company-data/
├── manifest.json
├── company.json
├── forms/
│   └── health-insurance.json
├── products/
│   └── health-insurance.json
├── knowledge/
│   ├── *.json
│   └── ...
└── sources.json
```

**Manifest** must identify `schema_version`, `data_version`, `product_type`, and the pack files.

**Company record** must clearly identify whether the company is fictional/demo data. Do not use a real insurer's brand identity as if it were the hackathon organisation.

**Product record** must identify a health insurance demo product and indicate whether its data is synthetic. Product facts may include only content approved for the prototype. Synthetic policy terms must be explicitly labelled as synthetic/demo-only and must never be represented as an actual market product.

**Form record** contains stages, sections and field definitions. The nine stable IDs in Section 3 must be present and assistance-enabled in the initial demonstration form. Other fields may be present for the onboarding flow; their assistance flag must be explicitly set.

**Knowledge record** minimum fields:

```json
{
  "id": "<stable-id>",
  "title": "<title>",
  "content": "<customer-facing factual content>",
  "content_type": "glossary|field_explanation|field_purpose|product_fact|faq",
  "status": "draft|approved",
  "applicable_product_ids": [],
  "applicable_field_ids": [],
  "applicable_stage_ids": [],
  "source_ids": [],
  "version": "1"
}
```

**Source record** must provide a stable ID, title/description, provenance type and optional URL/reference. Provenance types must distinguish at least `official_public_source`, `synthetic_demo_data`, and `team_authored`. Use citations/references for externally sourced facts. A synthetic demo fact must be labelled synthetic and must not be presented as a real insurer term.

Only records with `status: approved` may be imported into the agent's usable knowledge set. Draft/unreviewed records may remain in the pack but must not ground answers. Backend's data loader must validate the schema and report invalid/unapproved records rather than silently importing them for agent use.

**No-invention rule:** The agent must not create missing product facts. If a product option, limit, exclusion, waiting period or other term is not present in an approved product/knowledge record, the answer must say the information is unavailable and show the human-assistance button.

## 8. PostgreSQL responsibilities

Backend owns the database schema and migrations. The database must support these logical data categories:

- Customer account/registration information.
- Onboarding application and progress.
- Form versions, stages, sections and fields (or an equivalent persisted/configuration representation).
- Customer answers.
- Field-specific conversation sessions.
- Conversation messages.
- Company/product knowledge records and source metadata.
- A reserved place for human-assistance request data only if needed later. No workflow is required now.

At minimum, a conversation is associated with one application and one field. For the prototype, use one persistent conversation thread per `(application_id, field_id)`: reopening that field resumes its own thread; other fields have independent threads. This is the integration behaviour expected by the frontend and backend. If the team decides to use multiple threads per field, update this shared contract before implementation.

Do not let workers 1, 3 or 4 create/modify backend migrations. Company-data records are imported using backend-owned migration/seed tooling.

## 9. Privacy, security and responsible AI requirements

- Use synthetic customer data in the prototype and in prompts sent to external model services.
- Never commit API keys, passwords, tokens or database credentials. Use `.env.example` placeholders.
- Keep LLM credentials and provider calls in the backend/AI package; never expose them to the browser.
- Authenticate customers and verify application ownership before returning form data, answers or conversations.
- A connection ticket must be short-lived, single-use and bound to the authorised conversation/customer.
- Do not accept client-submitted product facts or knowledge text as grounding context.
- Send only the customer context relevant to the active field.
- Avoid logging full medical answers, full prompts or sensitive chat contents by default. Redact or minimise logs.
- The agent cannot invoke tools that update form answers, submit applications or perform underwriting.
- Display a clear limitation and human-assistance button when reliable information is unavailable. The button's action remains unimplemented.
- Mark all synthetic product/policy content clearly in the UI or its surrounding demo context so it cannot be mistaken for a real offer.

Authentication mechanism, password handling, exact authorisation implementation, data retention/deletion policy, deployment transport settings and detailed logging policy remain implementation decisions for the backend worker and must be documented.

## 10. Configuration boundaries

Use environment variables for deployment-specific configuration. The committed `.env.example` must contain placeholders only.

Minimum expected configuration names (workers may add more):

```dotenv
DATABASE_URL=
APP_ENV=development
API_BASE_URL=
WEB_ORIGIN=
LLM_BASE_URL=
LLM_API_KEY=
LLM_MODEL=
LLM_TIMEOUT_SECONDS=
```

- `DATABASE_URL` is consumed by FastAPI.
- `LLM_BASE_URL`, `LLM_API_KEY` and `LLM_MODEL` configure the OpenAI-compatible provider. The exact model/provider is a deployment configuration, not hardcoded in the agent.
- If local Qwen does not require an API key, the adapter must support an empty/unused key without committing a fake secret.
- The frontend must know the FastAPI base URL through public app configuration; it must never receive the LLM key.
- Do not assume that a provider is OpenAI-compatible merely because it is Gemini or Qwen. The selected endpoint must be tested against the required streaming chat-completions behaviour.

## 11. Shared testing and acceptance criteria

### 11.1 Frontend acceptance

- Customer can register/login using backend APIs.
- Customer can open the health insurance onboarding form and navigate its multi-step sections.
- Form is rendered from backend-provided configuration; the nine selected help topics are present.
- Question-mark controls are shown only where `assistance_enabled` is true.
- Assistant opens in a small side window.
- Current form state survives assistant open/close and stage navigation.
- Each field opens/resumes only its own conversation.
- Responses stream from WebSocket and render incrementally.
- `needs_human` and error states are visible; human-assistance button is shown but its workflow is not implemented.

### 11.2 Backend acceptance

- Registration/login and application endpoints are available.
- Form definitions and product data are read from the company-data pack through PostgreSQL, not duplicated in frontend constants.
- Customer answers and progress persist.
- Conversation creation is HTTP-based and is tied to the active application/field.
- Browser WebSocket requires a valid conversation ticket and relays typed agent events.
- Conversation messages are stored and field context is isolated.
- Only approved product/knowledge data is passed to the agent.

### 11.3 AI agent acceptance

- Agent is independently importable/testable without FastAPI or PostgreSQL.
- Agent consumes the shared `AgentRequest` and emits the shared typed events.
- It streams explanations for answerable questions.
- It uses only supplied approved grounding records for factual company/product statements.
- It does not invent missing terms or options; missing grounding results in `needs_human`.
- It handles follow-ups within the current field context.
- It refuses underwriting decisions, medical diagnosis/treatment, unauthorised answer changes and out-of-scope queries.
- It is tested with ambiguous input and prompt injection.

### 11.4 Company-data acceptance

- Pack passes schema validation.
- It contains the health insurance form definition and all nine stable field IDs.
- It contains product information and knowledge entries sufficient for the chosen demonstration questions, or explicitly marks gaps where content is not yet approved.
- Every factual record has provenance/source metadata.
- Synthetic company/product facts are marked as synthetic/demo-only.
- Draft/unapproved records cannot enter the agent's usable grounding context.
- Data pack is versioned and includes instructions for import/validation.

### 11.5 End-to-end acceptance

A synthetic customer logs in, opens a health insurance application, views a configured field, opens its side assistant, asks a question, receives streamed and grounded explanation, asks a follow-up, closes/reopens the assistant without losing form state, opens another field with a separate conversation, and receives an appropriate limitation plus human-assistance button when information is not available.

## 12. Independent development and integration rules

To keep the four jobs independently buildable:

1. **Frontend:** Build against mocked responses matching Sections 7.1–7.3. Do not wait for FastAPI.
2. **Backend:** Build HTTP routes and persistence against a stub `Agent` and a sample data pack matching Section 7.5. Do not wait for the final prompt/model.
3. **AI agent:** Build the package against fixture `AgentRequest` objects and fixture `grounding_context`; use an OpenAI-compatible fake/mock client for deterministic tests. Do not connect to PostgreSQL.
4. **Company data:** Build/validate the file pack using the canonical schema. Do not wait for database tables or backend imports.

Integration checkpoints:

- **Contract freeze:** Agree the JSON/API/WebSocket/agent/data-pack contracts before parallel coding.
- **Local completion:** Each worker demonstrates their own component with a mock/stub.
- **Backend + data:** Backend imports company-data pack and returns form/knowledge records.
- **Backend + agent:** Backend calls the agent package and translates events into browser WebSocket events.
- **Frontend + backend:** Frontend replaces mocks with FastAPI endpoints.
- **End-to-end:** Run Section 11.5 and record any known gaps.

Each worker must provide:
- Code in their owned directory.
- A short README with setup/run instructions.
- `.env.example` updates where relevant, with no secrets.
- Unit/component tests for their owned logic.
- A short list of assumptions, open issues and integration dependencies.
- At least one independently demonstrable path.

## 13. Explicitly unresolved decisions

Do not silently decide these on behalf of the team. Mark them in implementation notes until agreed:

- Final LLM provider/model: Google Gemini or locally hosted Qwen 3.5 4B.
- Actual LLM endpoint and whether its streaming API is compatible with the required client.
- Authentication/session implementation.
- Actual company/product content and the source/review process.
- Retrieval strategy for approved knowledge records.
- Exact wording, input types, options and validation rules for the nine assisted form fields.
- Exact registration fields and application lifecycle statuses.
- Exact HTTP request/response properties beyond the minimum contract above.
- WebSocket timeout/retry/cancellation/reconnect details.
- Human-assistance button action (not implemented now).
- Data retention/deletion and production-grade security requirements.

If one of these decisions blocks integration, raise it to the team and update this shared specification before independently changing the contract.
