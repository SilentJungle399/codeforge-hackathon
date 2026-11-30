# Contract: Company Data Pack

**Version:** 1.0.0  
**Owner:** Worker 4 (Company Data)  
**Consumers:** Worker 2 (FastAPI Backend), Worker 3 (AI Agent)

This document formalizes the file-based schema and structural contracts for `company-data/`.

## 1. Directory Structure

```text
company-data/
├── manifest.json
├── company.json
├── forms/
│   └── health-insurance.json
├── products/
│   └── health-insurance.json
├── knowledge/
│   └── <topic_or_field>.json
└── sources.json
```

## 2. File Schemas

### 2.1 manifest.json
```json
{
  "schema_version": "1.0.0",
  "data_version": "1.0.0",
  "product_type": "health_insurance",
  "company_file": "company.json",
  "sources_file": "sources.json",
  "form_files": ["forms/health-insurance.json"],
  "product_files": ["products/health-insurance.json"],
  "knowledge_files": ["knowledge/policy_type.json", "..."],
  "updated_at": "ISO-8601 string"
}
```

### 2.2 company.json
```json
{
  "id": "careguard-demo-insurance",
  "name": "CareGuard Demo Insurance Ltd.",
  "is_synthetic": true,
  "is_demo": true,
  "disclaimer": "Fictional company for hackathon prototype purposes only.",
  "description": "Fictional health insurance provider.",
  "contact": {
    "support_email": "demo-support@careguard.local",
    "helpline": "1800-000-DEMO"
  }
}
```

### 2.3 sources.json
Array of source items:
```json
[
  {
    "id": "src-irdai-reg-2016",
    "title": "IRDAI (Health Insurance) Regulations",
    "provenance_type": "official_public_source",
    "reference_url": "https://www.irdai.gov.in",
    "description": "Standard regulatory guidelines on health insurance definitions."
  }
]
```

### 2.4 forms/health-insurance.json
Form definition containing stages, sections, and fields:
```json
{
  "form_id": "health-insurance-onboarding",
  "form_version": "1.0.0",
  "product_type": "health_insurance",
  "stages": [
    {"id": "personal_details", "title": "Personal details", "order": 1},
    {"id": "product_selection", "title": "Product selection", "order": 2},
    {"id": "coverage_requirements", "title": "Coverage requirements", "order": 3},
    {"id": "document_upload", "title": "Documents", "order": 4},
    {"id": "risk_questionnaire", "title": "Medical history", "order": 5}
  ],
  "sections": [
    {"id": "proposer_info", "stage_id": "personal_details", "title": "Proposer details", "order": 1}
  ],
  "fields": [
    {
      "id": "sum_insured",
      "stage_id": "coverage_requirements",
      "section_id": "coverage",
      "label": "Sum Insured",
      "description": "Maximum medical coverage amount per policy year.",
      "input_type": "select",
      "options": [{"value": "500000", "label": "₹5,00,000"}],
      "required": true,
      "assistance_enabled": true,
      "help_topic": "sum_insured",
      "validation": {}
    }
  ]
}
```

### 2.5 products/health-insurance.json
```json
{
  "id": "careguard-shield-health",
  "name": "CareGuard Shield Health Plan (Demo)",
  "product_type": "health_insurance",
  "is_synthetic": true,
  "status": "approved",
  "version": "1.0.0",
  "description": "Demo comprehensive health insurance plan.",
  "source_ids": ["src-careguard-product-spec"],
  "supported_policy_types": ["individual", "family_floater"],
  "available_sum_insured": [300000, 500000, 1000000, 1500000],
  "available_policy_periods_years": [1, 2, 3],
  "waiting_periods": {
    "initial_waiting_period_days": 30,
    "pre_existing_diseases_months": 36,
    "specific_illnesses_months": 24
  },
  "key_benefits": [...],
  "key_exclusions": [...]
}
```

### 2.6 knowledge/*.json
Knowledge records adhere to:
```json
{
  "id": "kb-sum-insured-exp",
  "title": "Sum Insured Definition and Meaning",
  "content": "Sum insured is the maximum financial coverage...",
  "content_type": "field_explanation",
  "status": "approved",
  "applicable_product_ids": ["careguard-shield-health"],
  "applicable_field_ids": ["sum_insured"],
  "applicable_stage_ids": ["coverage_requirements"],
  "source_ids": ["src-irdai-reg-2016", "src-team-authored-fields"],
  "version": "1.0.0"
}
```
Only `status: "approved"` records may be ingested by the backend into the agent's grounding context.
