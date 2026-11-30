# Worker 1 Task Spec — Frontend (Next.js)

Read `PROJECT-SPEC.md` first. It is the source of truth for scope and contracts.

## Goal

Build the customer-facing health insurance onboarding experience in Next.js, including customer registration/login, a multi-step form, and a field-level AI assistant shown in a small side window.

## Owned directory

```text
apps/web/
```

You own frontend code only. Do not create database tables, write prompts, call the LLM provider directly, or hardcode insurer/product facts.

## Required functionality

1. Registration and login screens, calling FastAPI HTTP APIs.
2. Health insurance onboarding application entry and multi-step form navigation.
3. Render form pages, sections, fields, options and help flags from the backend form configuration.
4. Include the nine agreed assistance topics using the stable field IDs in `PROJECT-SPEC.md`.
5. Show the question-mark control only when `assistance_enabled` is true.
6. Open a compact side assistant window without navigating away from the form.
7. Preserve unsaved/current form state when the assistant opens, closes or the customer changes form steps.
8. Create or resume the current field's conversation through HTTP.
9. Connect to the returned WebSocket path, authenticate with the returned one-time ticket, send customer messages and render streamed response chunks.
10. Display source references when provided by the backend.
11. Display the assistant's limitation message and human-assistance button for `assistant_needs_human`. The button is a UI placeholder only; do not invent a support workflow or API call.
12. Keep conversations isolated by field. Switching to another field must load that field's own conversation and must not carry over the previous field's messages as context.
13. Provide loading, empty, disconnected, retry/error and streaming states.

## Integration contract

Use the HTTP and WebSocket contracts in `PROJECT-SPEC.md`, Sections 7.1–7.3. Do not invent routes or payload shapes. If a response property is still marked TBD, coordinate with the backend worker and update the shared contract before integrating.

The frontend must not send its own version of field labels/options/product terms as trusted context. It sends application/field identifiers; FastAPI loads authoritative context.

## Suggested internal components

- `RegistrationForm` / `LoginForm`
- `OnboardingLayout`
- `StepNavigation`
- `FormSection`
- `DynamicField` (renders based on `input_type`)
- `FieldHelpTrigger`
- `AssistantPanel`
- `ConversationMessages`
- `AssistantMessageInput`
- `SourceReferences`
- `HumanAssistancePlaceholder`

Names are suggestions, not required public interfaces.

## State requirements

- Keep form values in a persistent application-level state/store so opening/closing the assistant does not reset them.
- Maintain assistant state keyed by `field_id` and the returned `conversation_id`.
- Do not mix chat histories across fields.
- Handle streamed tokens incrementally; append tokens to the current assistant message until the completion/needs-human/error event arrives.
- Reconnect behaviour should be explicit in the UI. Do not silently discard the customer's typed message.

## Independent development

Start with mocked HTTP and WebSocket fixtures matching the shared contract. Include a mock mode that demonstrates:

- A customer opening the form.
- Navigating at least two stages/sections.
- Opening the assistant on one of the nine selected fields.
- Seeing streamed tokens and a follow-up.
- Switching to another field and seeing a separate conversation.
- Closing/reopening the assistant without losing form values.
- Seeing the needs-human state.

Replace mocks with FastAPI only after the backend publishes exact API examples/OpenAPI.

## Acceptance checklist

- [ ] Registration/login screens call the backend, not local hardcoded success handlers.
- [ ] Form is data-driven from the backend form definition.
- [ ] Nine agreed help topics use their stable IDs.
- [ ] Assistant opens as a small side window and does not obscure/reset the form state.
- [ ] Streamed assistant tokens appear incrementally.
- [ ] Each field has an independent persistent conversation.
- [ ] Source references and needs-human states render correctly.
- [ ] Human-assistance button is visible but has no invented action.
- [ ] UI handles API and WebSocket failures.
- [ ] Component tests cover form-state preservation, field switching and stream rendering.
- [ ] `apps/web/README.md` includes setup, run and test commands.

## Deliverables

- Complete Next.js application in `apps/web/`.
- Mock fixtures/tests for standalone demonstration.
- `.env.example` entries for the public API base URL only (no model secrets).
- Setup/run/test instructions and known limitations.
