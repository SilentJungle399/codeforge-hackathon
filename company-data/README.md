# Company Data Pack — Contextual AI Assistance for Health Insurance Onboarding

**Workstream:** Worker 4 — Company Data & Agent Knowledge  
**Contract Version:** 1.0.0  
**Specification Reference:** [PROJECT-SPEC.md](../PROJECT-SPEC.md) Section 7.5 & [tasks/04-company-data.md](../tasks/04-company-data.md)

---

## 1. Overview and Purpose

This directory contains the versioned, reviewable, file-based data pack for health insurance onboarding. It provides:
1. **Fictional Company Record (`company.json`)** with synthetic demo status disclosures.
2. **Provenance Register (`sources.json`)** cataloging official regulations, demo specs, and team-authored sources.
3. **Multi-Step Form Definition (`forms/health-insurance.json`)** defining 5 stages, sections, fields, input types, selectable options, validation rules, and assistance flags.
4. **Synthetic Product Specifications (`products/health-insurance.json`)** specifying the CareGuard Shield Health Plan (Demo).
5. **Curated Agent Grounding Knowledge (`knowledge/*.json`)** containing modular, customer-facing records with strict approval and provenance tracking.
6. **Data Pack Validator (`validate.py`)** guaranteeing schema conformity, referential integrity, and draft isolation.

---

## 2. Directory Layout

```text
company-data/
├── README.md                          # This documentation and provenance guide
├── manifest.json                      # Versioning, file inventory, and schema version
├── company.json                       # Fictional demo insurer identity and contact details
├── sources.json                       # Source provenance registry
├── forms/
│   └── health-insurance.json          # Multi-step form stages, sections, and fields
├── products/
│   └── health-insurance.json          # CareGuard Shield Health Plan (Demo) terms
├── knowledge/                         # Granular knowledge records for agent grounding
│   ├── policy_type.json               # Help topic: policy_type
│   ├── sum_insured.json               # Help topic: sum_insured
│   ├── policy_period.json             # Help topic: policy_period
│   ├── relationship_to_proposer.json  # Help topic: relationship_to_proposer
│   ├── occupation.json                # Help topic: occupation
│   ├── height_weight.json             # Help topic: height_weight
│   ├── pre_existing_conditions.json   # Help topic: pre_existing_conditions
│   ├── previous_illnesses_treatments.json # Help topic: previous_illnesses_treatments
│   ├── previous_health_insurance.json # Help topic: previous_health_insurance
│   ├── glossary.json                  # Standard insurance glossary terms
│   ├── product_limitations.json       # Explicit boundaries (maternity, OPD, international)
│   └── draft_records.json             # Isolated draft proposals for validator testing
├── validate.py                        # Automated schema and integrity validator
└── validation-report.txt              # Sample validation output
```

---

## 3. Initial Demonstration Fields (9 Help Topics)

In accordance with Section 3 of `PROJECT-SPEC.md`, the form explicitly provides all 9 initial demonstration fields with `assistance_enabled: true` and associated knowledge records:

| Field ID | Stage | Section | Input Type | Assistance Purpose |
|---|---|---|---|---|
| `policy_type` | `coverage_requirements` | `coverage` | `radio` | Explains Individual vs Family Floater structures and pooled limits. |
| `sum_insured` | `coverage_requirements` | `coverage` | `select` | Explains annual claim ceiling, approved tiers, and room rent capping. |
| `policy_period` | `coverage_requirements` | `coverage` | `radio` | Explains 1, 2, or 3-year tenures and multi-year premium discounts. |
| `relationship_to_proposer` | `personal_details` | `insured_person_details` | `select` | Explains insurable interest and who can be legally insured. |
| `occupation` | `personal_details` | `insured_person_details` | `select` | Explains occupational risk classification and underwriting relevance. |
| `height_weight` | `personal_details` | `insured_person_details` | `composite` | Explains Body Mass Index (BMI) baseline without medical diagnosis. |
| `pre_existing_conditions` | `risk_questionnaire` | `medical_declarations` | `radio` | Explains 36-month PED lookback, waiting periods, and Utmost Good Faith. |
| `previous_illnesses_treatments` | `risk_questionnaire` | `medical_declarations` | `radio` | Explains 48-month hospitalization and surgical treatment history. |
| `previous_health_insurance` | `risk_questionnaire` | `medical_declarations` | `radio` | Explains portability credit and waiting period waiver rules. |

---

## 4. Provenance Register and Sourcing

Every factual record in `products/` and `knowledge/` references one or more registered source IDs from `sources.json`:

1. **`src-irdai-health-reg-2016`** (`official_public_source`):
   - IRDAI (Health Insurance) Regulations, 2016 and Standardization Guidelines.
   - Provides official regulatory definitions for pre-existing diseases, waiting periods, portability, and claim settlements.
2. **`src-irdai-ped-guidelines-2020`** (`official_public_source`):
   - IRDAI Guidelines on Standardization of Exclusions in Health Insurance Contracts.
   - Governs exclusion standards, pre-existing condition lookback rules, and disclosure standards.
3. **`src-public-who-bmi-standards`** (`official_public_source`):
   - WHO Body Mass Index (BMI) Standards.
   - Standard reference for height and weight measurement in health profiles.
4. **`src-careguard-shield-spec-synthetic`** (`synthetic_demo_data`):
   - CareGuard Shield Health Plan Demo Product Specification.
   - Synthetic product terms authored exclusively for the hackathon prototype (sum insured tiers, waiting periods, room rent caps, copays).
5. **`src-team-authored-onboarding-glossary`** (`team_authored`):
   - Team-authored customer guidance clarifying form questions and user options.

---

## 5. Synthetic Content Disclosures & Guardrails

- **Company Identity:** CareGuard Demo Insurance Ltd. is a synthetic fictional entity. It is not an authorized insurer and does not issue real policies.
- **Product Terms:** All sum insured figures, discounts, and terms are synthetic demo data created solely for hackathon prototyping.
- **No Real Customer Data:** No real customer PII or sensitive medical records are stored in this data pack.
- **Explicit Limitations:** Explicit records document that maternity cover, outpatient (OPD) care, and international treatments are NOT offered under this plan. If asked about these, the assistant is grounded to state that they are unavailable and offer the human-assistance option.

---

## 6. Approval Workflow & Draft Isolation

Knowledge records strictly support two lifecycle states:
- **`status: "approved"`**: Content reviewed and validated by the team. Only approved records are ingested by the backend into PostgreSQL and passed to the agent's `grounding_context`.
- **`status: "draft"`**: Proposed or under-review content (e.g. `knowledge/draft_records.json`). The validator checks that draft records are flagged and never silently promoted to the agent's grounding context.

---

## 7. Running the Validator

Run the automated validator using Python 3:

```bash
# From workspace root
python company-data/validate.py

# Or from inside company-data directory
cd company-data
python validate.py
```

### Validation Checks Performed:
- Manifest syntax and required file existence.
- Global uniqueness of all IDs across sources, products, forms, fields, and knowledge items.
- Presence of all 9 required help-topic field IDs in the form definition.
- Verification of field metadata: stage, section, label, description, input type, options, required flag, and assistance flag.
- Valid input types (`text`, `textarea`, `number`, `select`, `radio`, `checkbox`, `date`, `composite`).
- Referential integrity: all `source_ids`, `product_ids`, `field_ids`, `stage_ids`, and `section_ids` reference valid entities.
- Synthetic disclosures on company and product records.
- Complete isolation and reporting of draft/unapproved records.

---

## 8. Integration Instructions

### For Worker 2 (FastAPI Backend):
- **Database Seeding:** Seed PostgreSQL tables (`forms`, `stages`, `sections`, `fields`, `products`, `knowledge_records`, `sources`) directly from these JSON files using a seed script (e.g., in `scripts/seed_company_data.py`).
- **Grounding Query Filter:** When querying knowledge records to construct the `AgentRequest.grounding_context`, ensure the SQL query includes `WHERE status = 'approved'`.

### For Worker 3 (AI Agent Package):
- Grounding context items will arrive with `record_id`, `title`, `content`, and `source_ids`.
- When an applicant asks about a field, retrieve the matching knowledge records where `applicable_field_ids` contains the current `field_id`.
- If no approved records match, trigger `needs_human`.

---

## 9. How to Update or Add Content

1. **Adding a New Field:**
   - Add field object to `forms/health-insurance.json` with unique `id`, valid `stage_id`, `section_id`, `input_type`, and `assistance_enabled`.
2. **Adding a Knowledge Record:**
   - Create or append to a file in `knowledge/`.
   - Ensure `id` is unique and follows `kb-<topic>-<suffix>`.
   - Set `status: "draft"` during drafting; update to `"approved"` only after team review.
   - Reference valid `source_ids` from `sources.json`.
3. **Re-run Validator:**
   - Run `python company-data/validate.py` and ensure 0 errors before committing.
