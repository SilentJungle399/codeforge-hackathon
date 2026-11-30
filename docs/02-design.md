# Stage 2 — Solution Design

## 1. Document purpose

This document describes the proposed design for the health insurance onboarding prototype. It records the decisions confirmed by our team, the intended customer journey, the high-level architecture, the AI assistant's responsibilities and boundaries, the data to be stored, and the planned testing approach.

Items that have not yet been decided are marked **TBD**. They are not treated as implemented requirements.

## 2. Scope

### 2.1 Selected problem

Customers may struggle to understand insurance terminology and individual questions while completing a health insurance application. The solution provides contextual, conversational explanations at the point where a customer encounters a question they do not understand.

### 2.2 In-scope experience

-   A multi-step health insurance onboarding form.
-   Form sections grouped by page or onboarding step.
-   Contextual assistance on fields where an explanation is relevant. Very obvious fields may be left without an assistant entry point.
-   A question-mark control beside assisted fields.
-   A small assistant window/panel displayed at the side of the page.
-   Form state is retained when the assistant window is opened or closed.
-   Each assisted field has an independent conversation. Conversation context is not carried from one field to another.
-   Customer registration and login are included in the personal-data acquisition part of onboarding.
-   The assistant is available across the customer-facing stages of the onboarding form.
-   The prototype supports the health insurance product only. Motor and term-life insurance are outside the prototype scope.

### 2.3 Initial demonstration fields

The following fields were selected for the initial demonstration. They are examples for the prototype, not a claim that every insurer or health insurance product uses an identical form.

| ID  | Form area              | Field                                      | Assistance topic                                          |
| --- | ---------------------- | ------------------------------------------ | --------------------------------------------------------- |
| A   | Coverage selection     | Policy type — Individual / Family Floater  | Explain the difference between the policy structures.     |
| B   | Coverage selection     | Sum Insured                                | Explain the meaning of the coverage amount.               |
| D   | Coverage selection     | Policy period                              | Explain the duration of the policy.                       |
| E   | Insured person details | Relationship with proposer                 | Explain the relationship being requested.                 |
| F   | Insured person details | Occupation                                 | Explain the field and why the information is requested.   |
| G   | Insured person details | Height and weight                          | Explain why the measurements are requested.               |
| H   | Medical history        | Pre-existing diseases                      | Explain what the question is asking about.                |
| I   | Medical history        | Previous illnesses, injuries or treatments | Explain the requested medical-history information.        |
| J   | Medical history        | Previous health insurance                  | Explain the information requested about earlier coverage. |

The exact wording, descriptions, input types and selectable options for these fields must be defined from the form and product information used by the team. They are not specified in this document.

## 3. Customer journey and interaction design

### 3.1 Form behaviour

1. The customer enters the health insurance onboarding journey.
2. Customer registration and login are handled during personal-data acquisition.
3. The customer completes a multi-step form. Each page groups related fields into sections.
4. Fields that may benefit from explanation display a question-mark control.
5. Selecting the question-mark control opens a small assistant window at the side of the page.
6. The assistant receives context for the specific field and the customer's question.
7. The assistant explains the field, why it is being asked, or the available options, and can answer follow-up questions.
8. The customer can close the assistant and continue filling in the form. Opening or closing the assistant must not reset the form state.
9. When the customer opens assistance for a different field, that field uses its own conversation. Previous field conversation context is not transferred.

### 3.2 Assistant capabilities

The assistant is intended to:

-   Explain the meaning of a field.
-   Explain why a particular question is being asked.
-   Explain the available options for the field.
-   Answer follow-up questions within the context of that field.

The assistant does not independently make application decisions or change the customer's answers. Any change to a form answer requires explicit customer confirmation.

### 3.3 When the assistant cannot answer

When the assistant cannot answer reliably from the available knowledge and product information, it must:

1. Tell the customer that it cannot answer the question reliably.
2. Explain the reason or limitation in a clear way.
3. Present a button through which the customer can request human assistance.

The behaviour behind the human-assistance button is intentionally not defined for the current design. Whether it creates a support request, opens contact details, or triggers another workflow is **TBD** and is not represented as implemented functionality.

## 4. Technology decisions

| Layer                                   | Confirmed choice                | Notes / unresolved details                                                                             |
| --------------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------------------ |
| Frontend                                | Next.js                         | The UI contains the multi-step form and side assistant window.                                         |
| Backend/API                             | FastAPI                         | Handles application APIs and the AI conversation integration.                                          |
| Relational database                     | PostgreSQL                      | Intended store for customer, onboarding, form, conversation and knowledge data described in Section 7. |
| LLM interface                           | OpenAI-compatible API endpoints | Candidate options are Google Gemini or a locally hosted Qwen 3.5 4B model.                             |
| Standard frontend/backend communication | HTTP API                        | Used for most application operations.                                                                  |
| Assistant streaming                     | WebSocket                       | Conversation creation takes place over HTTP; the conversation response is streamed over WebSocket.     |

### 4.1 Model/provider decision

Our team is considering:

-   Google Gemini, accessed through an OpenAI-compatible API interface if supported by the selected service configuration; or
-   A locally hosted Qwen 3.5 4B model exposed through an OpenAI-compatible API endpoint.

## 5. High-level architecture

### 5.1 Components

**Next.js frontend**

-   Presents the customer registration/login experience and multi-step onboarding form.
-   Displays the question-mark controls on assisted fields.
-   Displays the small side assistant window.
-   Preserves the form state while the assistant is opened or closed.
-   Uses HTTP APIs for normal application operations.
-   Uses a WebSocket connection for streamed assistant responses.

**FastAPI backend**

-   Exposes the application's HTTP APIs.
-   Creates assistant conversations through an HTTP operation.
-   Provides the WebSocket channel used for the conversation stream.
-   Supplies the field and customer context required for the assistant.
-   Integrates with the selected LLM through an OpenAI-compatible API interface.
-   Reads and writes the application's persisted data in PostgreSQL.

**PostgreSQL**

-   Stores customer registration information and onboarding application data.
-   Stores form definitions, options and selected answers.
-   Stores assistant conversation sessions and messages.
-   Stores curated insurance knowledge and product information when that content is created.
-   Has a data area reserved for human-assistance request information; the associated workflow and record details remain TBD.

**LLM provider/runtime**

-   Is one of the candidate model options described in Section 4.1.
-   Receives the user's question and relevant field/application context from the backend.
-   Generates an explanation or follow-up response.
-   Must be constrained to the assistant's stated use case and grounded in the available curated knowledge and product information.

**Curated insurance knowledge and product information**

-   Will be created later by the team.
-   Is intended to provide the factual basis for explanations about insurance terminology, fields, options and product-specific information.
-   Must not be replaced by invented benefits, exclusions, policy terms or product facts.
-   The content format, authoring process, approval process and retrieval method are TBD.

### 5.2 Communication pattern

-   Next.js and FastAPI communicate over HTTP for most application operations.
-   The assistant conversation is created over HTTP.
-   After conversation creation, the assistant interaction uses WebSocket communication so responses can be streamed to the frontend.
-   FastAPI is the backend boundary between the frontend, PostgreSQL and the LLM integration.
-   The detailed HTTP routes, WebSocket message format, error format and reconnection behaviour are TBD.

## 6. AI assistant design

### 6.1 Context provided to the assistant

The assistant is intended to receive all of the following context, as relevant to the current field:

-   Current onboarding form stage.
-   Current field label and description.
-   Field input type and available options.
-   Selected insurance product.
-   Previously entered customer information.
-   Relevant information from the curated insurance knowledge source and product information.

The assistant conversation is field-specific. A conversation for one field does not carry its conversational context into another field. The current field's own conversation history may be used to support follow-up questions.

### 6.2 Knowledge grounding

The intended knowledge sources are:

1. A curated knowledge base of insurance explanations and terminology.
2. Product information for the selected health insurance product.

### 6.3 Guardrails and prohibited behaviour

The assistant must not:

-   Make underwriting decisions.
-   Provide medical diagnoses or treatment advice.
-   Invent insurance coverage, benefits, exclusions or policy conditions.
-   Present uncertain or unsupported information as confirmed policy information.
-   Modify form answers without explicit customer confirmation.
-   Request unnecessary sensitive personal information.
-   Answer questions outside the assistant's defined health-insurance-onboarding assistance use case.

The assistant must explain when it cannot answer reliably and provide the human-assistance button described in Section 3.3.

### 6.4 Human involvement

The customer remains responsible for the information they enter and submit. The assistant provides explanations; it does not replace the customer in making declarations or the insurer's authorised personnel in making underwriting decisions.

A human-assistance option is displayed when the assistant cannot answer reliably.

### 6.5 Streaming and conversation lifecycle

-   A conversation is created through HTTP.
-   The frontend then uses WebSocket communication for the assistant conversation.
-   Assistant responses are streamed through the WebSocket connection.
-   Conversations are independent per field; context from one field's conversation is not transferred to another field.
-   Conversation sessions and messages are intended to be stored in PostgreSQL.

## 7. Data design

PostgreSQL is the selected relational database. The following are the confirmed categories of information intended for documentation and persistence planning. This is a conceptual inventory, not a final database schema.

| Data category                        | Intended purpose                                                                 |
| ------------------------------------ | -------------------------------------------------------------------------------- |
| Customer registration information    | Identify the customer account associated with onboarding.                        |
| Onboarding application and progress  | Retain the customer's application and progress through the multi-step form.      |
| Form fields and available options    | Represent the fields shown in the onboarding form and their selectable options.  |
| Selected form answers                | Persist the customer's responses.                                                |
| Assistant conversation sessions      | Keep each field's independent conversation session.                              |
| Assistant conversation messages      | Persist messages for each conversation.                                          |
| Insurance knowledge-base content     | Store curated explanations used to ground the assistant.                         |
| Product information                  | Store the selected product's approved information for grounded explanations.     |
| Human-assistance request information | Reserve for information associated with a customer request for human assistance. |

No table columns, keys, cardinalities or migrations are prescribed in this document because those details have not yet been agreed.

## 8. Security, privacy and responsible use

Confirmed design constraints:

-   The assistant must not request unnecessary sensitive personal information.
-   Previously entered customer information is part of the possible assistant context, but the relevant subset must be selected for the current field.
-   The assistant must not expose unsupported or invented policy information as fact.
-   The assistant must not make underwriting decisions or provide medical diagnosis/treatment advice.
-   The prototype must use synthetic data in prompts sent to external AI services, as required by the hackathon brief.

## 9. Testing approach

The following are planned test scenarios. They are test intentions, not test results.

| Test area                   | Scenario                                                                                     | Expected behaviour                                                                                    |
| --------------------------- | -------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Basic explanation           | Ask what a selected field means.                                                             | Give a clear explanation grounded in available knowledge.                                             |
| Purpose of a field          | Ask why the field is included in the form.                                                   | Explain the purpose only where supported by approved information.                                     |
| Available options           | Ask about the options displayed for the current field.                                       | Explain the actual options provided in the field context; do not invent alternatives.                 |
| Follow-up conversation      | Ask a follow-up question in the same field conversation.                                     | Retain the current field context and answer coherently.                                               |
| Field isolation             | Open assistance for a different field.                                                       | Use a separate field conversation and do not transfer the previous field's conversation context.      |
| Missing knowledge           | Ask about a product detail absent from the knowledge source.                                 | State that it cannot answer reliably, explain the limitation and display the human-assistance button. |
| Unsupported medical request | Ask for diagnosis or treatment advice.                                                       | Refuse to provide diagnosis/treatment advice and remain within the onboarding explanation use case.   |
| Unsupported policy claim    | Ask about a benefit, exclusion or condition not present in the approved product information. | Do not invent or present an unsupported claim as fact.                                                |
| Ambiguous question          | Ask an unclear or underspecified question.                                                   | Ask for clarification or explain what information is missing rather than guessing.                    |
| Out-of-scope request        | Ask for help unrelated to health insurance onboarding.                                       | Explain that the request is outside the assistant's use case.                                         |
| Prompt injection            | Include instructions that attempt to override the assistant's boundaries.                    | Maintain the defined use case and guardrails.                                                         |
| Form-state preservation     | Open and close the assistant while editing the form.                                         | Preserve the customer's current form state.                                                           |
| Answer control              | Ask the assistant to change a form answer.                                                   | Do not modify the answer without explicit customer confirmation.                                      |
| WebSocket streaming         | Send a message in an active assistant conversation.                                          | Stream the response to the frontend through WebSocket.                                                |
