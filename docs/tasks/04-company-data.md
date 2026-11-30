# Worker 4 Task Spec — Company Data and Agent Knowledge

Read `PROJECT-SPEC.md` first. It is the source of truth for scope and contracts.

## Goal

Create the versioned, reviewable company-data pack that FastAPI stores in PostgreSQL and uses to ground the AI agent. This workstream supplies the facts and form configuration; it does not implement the application or the AI model.

## Owned directory

```text
company-data/
```

Do not modify backend migrations, build frontend components, write agent prompts or implement API endpoints.

## Required data-pack contents

Use the structure in `PROJECT-SPEC.md` Section 7.5:

```text
company-data/
├── manifest.json
├── company.json
├── forms/
│   └── health-insurance.json
├── products/
│   └── health-insurance.json
├── knowledge/
│   └── *.json
└── sources.json
```

### 1. Company information

Provide only the organisation information required by the prototype. If the company is fictional, label it clearly as demo/synthetic. Do not imply it is a real insurer.

### 2. Health insurance product information

Prepare the product information needed to demonstrate the selected form. Product-specific benefits, limits, exclusions, waiting periods, policy periods, eligibility conditions and other terms must be explicitly sourced or explicitly labelled as synthetic demo facts. Do not copy a real insurer's product and present it as the fictional company's product.

Do not make up policy facts and label them as real. If a required product detail is not known/approved, leave it unavailable and document the gap. The agent must be able to say it does not have the information.

### 3. Form definition

Create the initial health insurance multi-step form definition. Include stages, section grouping, fields, labels, descriptions, input types, selectable options, required/validation metadata and `assistance_enabled`.

The initial form must include these stable help-topic IDs:

- `policy_type`
- `sum_insured`
- `policy_period`
- `relationship_to_proposer`
- `occupation`
- `height_weight`
- `pre_existing_conditions`
- `previous_illnesses_treatments`
- `previous_health_insurance`

Set the initial nine topics as assistance-enabled. Other obvious fields may have `assistance_enabled: false`. Use the stage/section structure for a multi-step form. The frontend renders this definition; it must not maintain a competing hardcoded form catalogue.

Exact labels/options and validation rules must come from the curated demo form/product information and be reviewed by the team. Do not assume every insurer uses the same form or field wording.

### 4. Curated knowledge records

Create concise customer-facing records that allow the assistant to answer the agreed use cases:

- Meaning of each selected field.
- Why the information is requested, but only where a reliable source supports the explanation.
- Meaning of the options actually present in the demo form/product.
- Relevant glossary terms and product facts needed for follow-up questions.

Use the knowledge record schema in `PROJECT-SPEC.md` Section 7.5. Each record must have applicable field/product/stage metadata and source IDs. Prefer small, focused records rather than one large document.

### 5. Source register and approval status

Every factual record must have provenance. Distinguish:

- `official_public_source` — sourced from an identifiable official/public document; include source title and URL/reference where available.
- `synthetic_demo_data` — invented only as a clearly labelled fictional/demo fact for this prototype; never represent it as an actual market policy.
- `team_authored` — explanatory wording written by the team; identify the sources/records it is based on where it makes factual claims.

Each knowledge record must be `draft` or `approved`. Only `approved` records may be used to ground the agent. Have the team review the content before marking it approved. Keep draft content out of the agent's usable dataset.

## No-invention rule

This worker authors and organises the data pack; the AI agent must not invent facts outside it. Do not leave gaps disguised as facts. When information is unavailable, make that absence explicit in the relevant record/manifest so the agent can decline to answer.

Use no real customer personal data. Any example customer data required for demo fixtures must be synthetic and stored outside the company knowledge pack unless it is specifically part of a test fixture.

## Validation requirements

Provide a validator that checks:

- Manifest and data-pack schema version.
- Required files exist and parse.
- Stable IDs are unique.
- All nine help-topic field IDs exist in the form.
- Every field has required metadata and explicit `assistance_enabled` value.
- Every product/knowledge record has status and provenance metadata.
- Every `source_id` referenced by a knowledge/product record exists in `sources.json`.
- No approved content references a missing product/field.
- Synthetic product facts are clearly marked synthetic/demo-only.
- Draft/unapproved records are reported and never silently promoted.

The backend worker owns import into PostgreSQL. Supply the pack and validation utility; do not create database migrations or duplicate the backend import code.

## Independent development

- Develop and validate the pack using the schema in `PROJECT-SPEC.md`.
- Include representative content for each selected help topic, or document exactly which topics cannot yet be supported due to missing approved facts.
- You may use fixture sources and clearly labelled synthetic demo facts. Do not create real-world policy claims without a source.
- Deliver sample validation output and a README explaining provenance, approval status and how to add/update content.

## Acceptance checklist

- [ ] Required directory/files exist and parse.
- [ ] Form contains all nine stable help-topic IDs.
- [ ] Form is multi-step and grouped into sections.
- [ ] Field labels, input types, options and validations are explicit, not left to frontend inference.
- [ ] Product data identifies its synthetic/demo status where applicable.
- [ ] Knowledge covers the agreed assistance topics or records their missing-information status.
- [ ] Every factual record has a source/provenance entry.
- [ ] Only reviewed approved records are agent-eligible.
- [ ] Validator catches duplicate IDs, missing sources, invalid references and malformed data.
- [ ] No real customer personal data is included.
- [ ] `company-data/README.md` documents sources, synthetic content, approvals, validation and update procedure.

## Deliverables

- Versioned company-data pack.
- Health insurance form definition with the nine selected help topics.
- Product information and curated knowledge records.
- Source/provenance register and content approval status.
- Data-pack validator and sample validation report.
- README with data provenance and update instructions.
