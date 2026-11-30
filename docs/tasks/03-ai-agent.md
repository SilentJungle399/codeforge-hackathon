# Worker 3 Task Spec — AI Agent

Read `PROJECT-SPEC.md` first. It is the source of truth for scope and contracts.

## Goal

Build an independently testable Python agent package that explains health-insurance onboarding fields using only approved grounding context supplied by FastAPI. It must support follow-up questions and stream response tokens.

## Owned directory

```text
packages/ai_agent/
```

The package is imported by FastAPI in the initial architecture. Do not create a public HTTP/WebSocket server, database schema, browser UI or company-data content.

## Responsibilities

1. Implement the agent instructions/system prompt.
2. Connect to a configurable OpenAI-compatible chat-completions endpoint.
3. Support streaming generation.
4. Consume the shared `AgentRequest` structure.
5. Use only the approved `grounding_context` provided by the backend for company/product facts.
6. Explain field meaning, why a question is asked and options available in the active form.
7. Answer follow-up questions using only the conversation history for the active field.
8. Emit typed events according to the shared `AgentEvent` contract.
9. Detect unsupported/out-of-scope requests and return a needs-human response.
10. Include tests for grounded answers, missing information, ambiguity, prohibited requests, prompt injection and streaming.

## Non-negotiable behaviour

The agent must not:

- Make underwriting, eligibility or risk acceptance decisions.
- Diagnose, prescribe treatment or provide medical advice.
- Invent product benefits, coverage, limits, exclusions, waiting periods, policy conditions or field options.
- Present unsupported information as confirmed fact.
- Tell the customer how to answer or alter medical declarations.
- Change application values, submit a form or call tools that mutate customer data.
- Ask for unnecessary sensitive information.
- Answer questions unrelated to health insurance onboarding assistance.

If no relevant approved grounding context is provided, do not call the model to improvise a product/insurance answer. Emit `needs_human` with a clear customer-facing explanation.

When grounding is available, the prompt must explicitly constrain factual claims to the supplied context. Include source identifiers in the final event when the response used source material. Do not fabricate source IDs or URLs.

A language model can still produce unsupported text despite instructions. Add tests/validation appropriate to the chosen model path, record known limitations, and prefer needs-human over a speculative answer. Do not describe the system as guaranteeing zero hallucinations.

## Shared interface

Implement an async streaming function (for example, `stream_answer(request)`) whose input matches `AgentRequest` in `PROJECT-SPEC.md` Section 7.4 and whose async iterator yields:

- `token`: `{ "type": "token", "text": "..." }`
- `source`: `{ "type": "source", "source_id": "...", "title": "..." }`
- `complete`: `{ "type": "complete" }`
- `needs_human`: `{ "type": "needs_human", "text": "...", "reason_code": "..." }`
- `error`: `{ "type": "error", "code": "...", "message": "..." }`

Document the exact Python types and import path in `contracts/agent-interface.md`. FastAPI owns mapping these events to browser WebSocket events.

The request contains:
- Current product, stage and field metadata.
- Relevant customer context pre-filtered by backend.
- Conversation history for this field only.
- Current user message.
- Approved grounding records with source IDs.

Do not query PostgreSQL or call company-data files directly. The backend owns retrieval and passes the results in the request.

## Model configuration

Support generic environment configuration:

```dotenv
LLM_BASE_URL=
LLM_API_KEY=
LLM_MODEL=
LLM_TIMEOUT_SECONDS=
```

The team is considering Google Gemini or locally hosted Qwen 3.5 4B, but neither is selected. Do not hardcode a provider/model. Confirm the selected endpoint supports the OpenAI-compatible streaming behaviour before integration. Support an empty/unused API key where the local runtime does not require one.

Do not expose credentials to the frontend or include real keys in fixtures. Use mock/fake LLM clients for deterministic unit tests.

## Independent development

- Provide fixture `AgentRequest` payloads for the nine selected field IDs.
- Provide fixture approved and missing grounding contexts.
- Allow a fake streaming client so the package can be tested without a network/model key.
- Include an optional real-provider smoke test that is disabled unless environment variables are configured.
- Keep FastAPI/PostgreSQL imports out of the core agent package.

## Acceptance checklist

- [ ] Package can be imported and tested independently of FastAPI/PostgreSQL.
- [ ] Input/output types match the shared agent contract.
- [ ] Model endpoint/model are environment-configurable.
- [ ] Streamed text is yielded as token events.
- [ ] No approved grounding context returns needs-human without model-based guessing.
- [ ] Follow-up response uses only the active field conversation history.
- [ ] Out-of-scope, underwriting and medical advice requests are rejected/redirected.
- [ ] Unsupported product facts are not invented.
- [ ] Prompt injection tests do not override the agent's boundaries.
- [ ] Errors are surfaced as typed events without leaking secrets or raw stack traces.
- [ ] Tests work with a fake LLM client and no external API key.
- [ ] `packages/ai_agent/README.md` documents setup, configuration, interface, tests and known limitations.

## Deliverables

- Importable Python agent package.
- Provider adapter for OpenAI-compatible streaming API.
- Prompt/policy implementation.
- Typed request/event models.
- Unit/evaluation tests and sample requests.
- Setup and integration documentation.
