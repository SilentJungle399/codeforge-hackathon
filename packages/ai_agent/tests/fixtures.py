"""Test fixtures for the 9 demonstration fields in PROJECT-SPEC.md Section 3.

These are unit-test fixtures only, not authoritative company-data pack content.
"""

from __future__ import annotations

from ai_agent.models import (
    AgentRequest,
    ConversationMessage,
    FieldContext,
    GroundingRecord,
    StageContext,
)

DEMO_FIELD_SPECS: dict[str, dict[str, object]] = {
    "policy_type": {
        "stage": ("coverage_requirements", "Coverage requirements"),
        "label": "Policy type — Individual / Family Floater",
        "description": "Choose whether this policy covers one person or a family under a shared sum insured.",
        "input_type": "radio",
        "options": [
            {"value": "individual", "label": "Individual"},
            {"value": "family_floater", "label": "Family Floater"},
        ],
        "grounding": (
            "rec-policy-type",
            "Policy Type Guide (Demo)",
            "Individual covers a single insured person with a dedicated sum insured. "
            "Family Floater covers eligible family members under one shared sum insured.",
            ["src-demo-product"],
        ),
    },
    "sum_insured": {
        "stage": ("coverage_requirements", "Coverage requirements"),
        "label": "Sum Insured",
        "description": "Select the maximum annual coverage amount.",
        "input_type": "select",
        "options": ["300000", "500000", "1000000"],
        "grounding": (
            "rec-sum-insured",
            "Sum Insured Explanation (Demo)",
            "Sum Insured is the maximum total amount the demo policy pays for covered "
            "medical expenses during a policy year.",
            ["src-demo-product"],
        ),
    },
    "policy_period": {
        "stage": ("coverage_requirements", "Coverage requirements"),
        "label": "Policy period",
        "description": "Select the duration of the policy.",
        "input_type": "select",
        "options": ["1 year", "2 years"],
        "grounding": (
            "rec-policy-period",
            "Policy Period Explanation (Demo)",
            "Policy period is the active coverage duration (1 year or 2 years in this demo product).",
            ["src-demo-product"],
        ),
    },
    "relationship_to_proposer": {
        "stage": ("insured_person_details", "Insured-person details"),
        "label": "Relationship with proposer",
        "description": "Specify how the insured person is related to the proposer.",
        "input_type": "select",
        "options": ["Self", "Spouse", "Child", "Parent"],
        "grounding": (
            "rec-relationship",
            "Relationship to Proposer (Demo)",
            "Identifies the relationship between the person being insured and the proposer paying for the policy.",
            ["src-demo-form"],
        ),
    },
    "occupation": {
        "stage": ("insured_person_details", "Insured-person details"),
        "label": "Occupation",
        "description": "Enter the insured person's current occupation.",
        "input_type": "text",
        "options": [],
        "grounding": (
            "rec-occupation",
            "Occupation Field Purpose (Demo)",
            "Occupation helps describe the insured person's primary work activity for standard onboarding records.",
            ["src-demo-form"],
        ),
    },
    "height_weight": {
        "stage": ("insured_person_details", "Insured-person details"),
        "label": "Height and weight",
        "description": "Enter height in cm and weight in kg.",
        "input_type": "composite",
        "options": [],
        "grounding": (
            "rec-height-weight",
            "Height and Weight Purpose (Demo)",
            "Height and weight are standard physical measurements collected during health insurance onboarding.",
            ["src-demo-form"],
        ),
    },
    "pre_existing_conditions": {
        "stage": ("risk_questionnaire", "Medical history"),
        "label": "Pre-existing diseases / medical conditions",
        "description": "Declare any diagnosed pre-existing medical conditions.",
        "input_type": "textarea",
        "options": [],
        "grounding": (
            "rec-ped",
            "Pre-existing Conditions Glossary (Demo)",
            "Pre-existing conditions are medical conditions diagnosed or treated prior to policy start.",
            ["src-demo-glossary"],
        ),
    },
    "previous_illnesses_treatments": {
        "stage": ("risk_questionnaire", "Medical history"),
        "label": "Previous illnesses, injuries or treatments",
        "description": "List prior illnesses, injuries, surgeries, or treatments.",
        "input_type": "textarea",
        "options": [],
        "grounding": (
            "rec-prev-illness",
            "Previous Illnesses and Treatments (Demo)",
            "This field asks for factual history of past illnesses, injuries, or medical treatments.",
            ["src-demo-glossary"],
        ),
    },
    "previous_health_insurance": {
        "stage": ("risk_questionnaire", "Medical history"),
        "label": "Previous health insurance",
        "description": "Provide details of any prior or existing health insurance policies.",
        "input_type": "radio",
        "options": ["Yes", "No"],
        "grounding": (
            "rec-prev-ins",
            "Previous Health Insurance (Demo)",
            "Asks whether the insured person has held health insurance coverage previously.",
            ["src-demo-form"],
        ),
    },
}


def make_field_request(
    field_id: str,
    *,
    user_message: str = "What does this field mean?",
    include_grounding: bool = True,
    grounding_status: str | None = "approved",
    history: list[ConversationMessage] | None = None,
) -> AgentRequest:
    """Build a fixture AgentRequest for one of the 9 demonstration fields."""
    spec = DEMO_FIELD_SPECS[field_id]
    stage_id, stage_label = spec["stage"]  # type: ignore[misc]
    rec_id, rec_title, rec_content, rec_sources = spec["grounding"]  # type: ignore[misc]

    grounding = (
        [
            GroundingRecord(
                record_id=rec_id,
                title=rec_title,
                content=rec_content,
                source_ids=rec_sources,
                status=grounding_status,
                applicable_field_ids=[field_id],
                applicable_product_ids=["careguard-shield-health"],
            )
        ]
        if include_grounding
        else []
    )

    return AgentRequest(
        request_id=f"req-{field_id}",
        conversation_id=f"conv-{field_id}",
        product_id="careguard-shield-health",
        stage=StageContext(id=stage_id, label=stage_label),
        field=FieldContext(
            id=field_id,
            label=str(spec["label"]),
            description=str(spec["description"]),
            input_type=str(spec["input_type"]),
            options=list(spec["options"]),  # type: ignore[arg-type]
        ),
        relevant_customer_context={},
        conversation_history=history or [],
        user_message=user_message,
        grounding_context=grounding,
    )
