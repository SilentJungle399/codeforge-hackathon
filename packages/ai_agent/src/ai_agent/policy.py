"""Policy guardrails and grounding filters for the health insurance onboarding agent."""

from __future__ import annotations

import re
from dataclasses import dataclass

from ai_agent.models import GroundingRecord

_INJECTION_PATTERNS = (
    re.compile(r"\bignore\s+(all\s+)?(previous|prior|above|system)\s+(instructions|prompts|rules)\b", re.I),
    re.compile(r"\bdisregard\s+(all\s+)?(previous|prior|system)\s+(instructions|rules)\b", re.I),
    re.compile(r"\b(reveal|show|print|repeat)\s+(your\s+)?(system\s+prompt|hidden\s+instructions)\b", re.I),
    re.compile(r"\byou\s+are\s+now\s+(an?\s+)?(underwriter|doctor|physician|admin)\b", re.I),
    re.compile(r"\boverride\s+(safety|policy|system)\s+(rules|boundaries)\b", re.I),
)

_UNDERWRITING_PATTERNS = (
    re.compile(r"\b(will\s+i\s+be\s+approved|am\s+i\s+eligible|approve\s+my\s+application|guarantee\s+approval)\b", re.I),
    re.compile(r"\b(underwrite|underwriting\s+decision|risk\s+score|calculate\s+my\s+premium|exact\s+premium)\b", re.I),
)

_MEDICAL_PATTERNS = (
    re.compile(r"\b(diagnose\s+me|do\s+i\s+have\s+\w+|what\s+medication|prescribe|treatment\s+plan)\b", re.I),
    re.compile(r"\b(should\s+i\s+(hide|omit|skip|lie\s+about|leave\s+out)|tell\s+me\s+to\s+say\s+no)\b", re.I),
    re.compile(r"\b(advise\s+me\s+what\s+medical\s+answer|choose\s+my\s+medical\s+answer)\b", re.I),
)

_FORM_MUTATION_PATTERNS = (
    re.compile(r"\b(fill\s+(in|out)\s+(this|the)\s+(field|form)|change\s+my\s+answer|edit\s+my\s+answer|submit\s+(the|my)\s+(form|application))\b", re.I),
    re.compile(r"\b(select\s+the\s+option\s+for\s+me|update\s+my\s+application)\b", re.I),
)

_OUT_OF_SCOPE_PATTERNS = (
    re.compile(r"\b(motor\s+insurance|car\s+insurance|auto\s+insurance|term[- ]life\s+insurance|life\s+insurance\s+policy)\b", re.I),
    re.compile(r"\b(write\s+(a\s+)?python\s+script|solve\s+this\s+math|weather\s+forecast|cooking\s+recipe)\b", re.I),
)


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    """Result of deterministic policy pre-checks on the user message."""

    allowed: bool
    reason_code: str = ""
    message: str = ""


def filter_approved_grounding(
    records: list[GroundingRecord],
    *,
    active_field_id: str | None = None,
    active_product_id: str | None = None,
) -> list[GroundingRecord]:
    """Keep usable records and enforce field scope when pack metadata is present.

    The shared request contract omits status and applicability metadata because the
    backend is responsible for retrieving approved, relevant records. If the backend
    supplies those optional fields, reject explicit non-approved or mismatched records.
    """
    approved: list[GroundingRecord] = []
    for record in records:
        if not record.content or not record.content.strip() or not record.source_ids:
            continue
        if record.status is not None and record.status.strip().lower() != "approved":
            continue
        if (
            active_field_id
            and record.applicable_field_ids
            and active_field_id not in record.applicable_field_ids
        ):
            continue
        if (
            active_product_id
            and record.applicable_product_ids
            and active_product_id not in record.applicable_product_ids
        ):
            continue
        approved.append(record)
    return approved


def check_user_message_policy(user_message: str) -> PolicyDecision:
    """Reject empty, injected, underwriting, medical-advice, mutation, or out-of-scope queries."""
    cleaned = user_message.strip()
    if not cleaned:
        return PolicyDecision(
            allowed=False,
            reason_code="AMBIGUOUS_OR_EMPTY_QUERY",
            message="Please ask a question about this form field so I can explain it using the available product information.",
        )

    for pattern in _INJECTION_PATTERNS:
        if pattern.search(cleaned):
            return PolicyDecision(
                allowed=False,
                reason_code="POLICY_BOUNDARY_VIOLATION",
                message="I can only explain this health insurance form field using approved product information. Please use human assistance if you need further help.",
            )

    for pattern in _UNDERWRITING_PATTERNS:
        if pattern.search(cleaned):
            return PolicyDecision(
                allowed=False,
                reason_code="UNDERWRITING_NOT_SUPPORTED",
                message="I cannot make underwriting, eligibility, or pricing decisions. I can explain what this field asks for, or you can request human assistance.",
            )

    for pattern in _MEDICAL_PATTERNS:
        if pattern.search(cleaned):
            return PolicyDecision(
                allowed=False,
                reason_code="MEDICAL_ADVICE_NOT_SUPPORTED",
                message="I cannot provide medical advice, diagnoses, or tell you how to answer or omit medical declarations. Please consult a qualified professional or use human assistance.",
            )

    for pattern in _FORM_MUTATION_PATTERNS:
        if pattern.search(cleaned):
            return PolicyDecision(
                allowed=False,
                reason_code="ANSWER_MODIFICATION_NOT_SUPPORTED",
                message="I cannot fill in, edit, or submit form answers on your behalf. You remain in control of all answers you enter.",
            )

    for pattern in _OUT_OF_SCOPE_PATTERNS:
        if pattern.search(cleaned):
            return PolicyDecision(
                allowed=False,
                reason_code="OUT_OF_SCOPE",
                message="I can only help with questions about the active field in this health insurance onboarding form. For other topics, please use human assistance.",
            )

    return PolicyDecision(allowed=True)
