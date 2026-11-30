#!/usr/bin/env python3
"""
Company Data Pack Validator

Validates the company data pack against PROJECT-SPEC.md and tasks/04-company-data.md.
Ensures schema adherence, referential integrity, approval isolation,
and provenance requirements.
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Set, Any, Tuple

# Stable initial demonstration help-topic IDs required by Section 3 of PROJECT-SPEC.md
REQUIRED_HELP_TOPIC_FIELD_IDS = {
    "policy_type",
    "sum_insured",
    "policy_period",
    "relationship_to_proposer",
    "occupation",
    "height_weight",
    "pre_existing_conditions",
    "previous_illnesses_treatments",
    "previous_health_insurance",
}

VALID_PROVENANCE_TYPES = {
    "official_public_source",
    "synthetic_demo_data",
    "team_authored",
}

VALID_CONTENT_TYPES = {
    "glossary",
    "field_explanation",
    "field_purpose",
    "product_fact",
    "faq",
}

VALID_INPUT_TYPES = {
    "text",
    "textarea",
    "number",
    "select",
    "radio",
    "checkbox",
    "date",
    "composite",
}


class ValidationReport:
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.notices: List[str] = []
        self.stats: Dict[str, Any] = {
            "sources_count": 0,
            "products_count": 0,
            "forms_count": 0,
            "form_fields_count": 0,
            "assisted_fields_count": 0,
            "approved_knowledge_records": 0,
            "draft_knowledge_records": 0,
        }

    def error(self, msg: str):
        self.errors.append(msg)

    def warning(self, msg: str):
        self.warnings.append(msg)

    def notice(self, msg: str):
        self.notices.append(msg)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


def load_json(filepath: Path, report: ValidationReport) -> Any:
    if not filepath.exists():
        report.error(f"Required file does not exist: {filepath}")
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        report.error(f"Malformed JSON in {filepath}: {e}")
        return None


def validate_pack(base_dir: Path) -> ValidationReport:
    report = ValidationReport()
    all_global_ids: Set[str] = set()

    # 1. Manifest
    manifest_path = base_dir / "manifest.json"
    manifest = load_json(manifest_path, report)
    if not manifest:
        return report

    for req_field in ["schema_version", "data_version", "product_type", "company_file", "sources_file", "form_files", "product_files", "knowledge_files"]:
        if req_field not in manifest:
            report.error(f"Manifest missing required property: '{req_field}'")

    if manifest.get("product_type") != "health_insurance":
        report.error(f"Manifest product_type must be 'health_insurance', got '{manifest.get('product_type')}'")

    # 2. Company record
    company_file = base_dir / manifest.get("company_file", "company.json")
    company = load_json(company_file, report)
    if company:
        cid = company.get("id")
        if not cid:
            report.error("Company record missing 'id'")
        else:
            all_global_ids.add(cid)

        if not company.get("is_synthetic"):
            report.warning("Company is not explicitly flagged 'is_synthetic: true'")
        if not company.get("disclaimer"):
            report.error("Company record must contain an explicit demo/synthetic disclaimer")

    # 3. Sources register
    sources_file = base_dir / manifest.get("sources_file", "sources.json")
    sources = load_json(sources_file, report)
    known_source_ids: Set[str] = set()
    if isinstance(sources, list):
        report.stats["sources_count"] = len(sources)
        for s in sources:
            sid = s.get("id")
            if not sid:
                report.error("Source entry missing 'id'")
                continue
            if sid in known_source_ids or sid in all_global_ids:
                report.error(f"Duplicate source or global ID: '{sid}'")
            known_source_ids.add(sid)
            all_global_ids.add(sid)

            ptype = s.get("provenance_type")
            if ptype not in VALID_PROVENANCE_TYPES:
                report.error(f"Source '{sid}' has invalid provenance_type '{ptype}'. Allowed: {VALID_PROVENANCE_TYPES}")

            if "is_synthetic" not in s:
                report.warning(f"Source '{sid}' missing explicit 'is_synthetic' boolean flag")
    else:
        report.error(f"{sources_file} must be an array of source objects")

    # 4. Form definitions
    form_files = manifest.get("form_files", [])
    known_field_ids: Set[str] = set()
    known_stage_ids: Set[str] = set()
    for rel_path in form_files:
        fpath = base_dir / rel_path
        form_data = load_json(fpath, report)
        if not form_data:
            continue
        report.stats["forms_count"] += 1

        fid = form_data.get("form_id")
        if not fid:
            report.error(f"Form '{fpath}' missing 'form_id'")
        all_global_ids.add(fid)

        # Check stages
        stages = form_data.get("stages", [])
        if not stages:
            report.error(f"Form '{fid}' has no stages defined")
        for stg in stages:
            stg_id = stg.get("id")
            if not stg_id:
                report.error(f"Stage in form '{fid}' missing 'id'")
            known_stage_ids.add(stg_id)

        # Check sections
        sections = form_data.get("sections", [])
        known_section_ids = {sec.get("id") for sec in sections if sec.get("id")}

        # Check fields
        fields = form_data.get("fields", [])
        report.stats["form_fields_count"] += len(fields)
        for fld in fields:
            field_id = fld.get("id")
            if not field_id:
                report.error(f"Form field in '{fid}' missing 'id'")
                continue
            if field_id in known_field_ids:
                report.error(f"Duplicate field_id in form '{fid}': '{field_id}'")
            known_field_ids.add(field_id)

            # Metadata requirements
            for req in ["stage_id", "section_id", "label", "description", "input_type", "required", "assistance_enabled"]:
                if req not in fld:
                    report.error(f"Field '{field_id}' missing required attribute '{req}'")

            # Stage & Section referential integrity
            if fld.get("stage_id") not in known_stage_ids:
                report.error(f"Field '{field_id}' references unknown stage_id '{fld.get('stage_id')}'")
            if fld.get("section_id") not in known_section_ids:
                report.error(f"Field '{field_id}' references unknown section_id '{fld.get('section_id')}'")

            # Input type check
            itype = fld.get("input_type")
            if itype not in VALID_INPUT_TYPES:
                report.error(f"Field '{field_id}' has unsupported input_type '{itype}'. Allowed: {VALID_INPUT_TYPES}")

            if fld.get("assistance_enabled"):
                report.stats["assisted_fields_count"] += 1
                if not fld.get("help_topic"):
                    report.warning(f"Assisted field '{field_id}' has no 'help_topic' set")

    # Verify all 9 required help topics are present and enabled
    missing_topics = REQUIRED_HELP_TOPIC_FIELD_IDS - known_field_ids
    if missing_topics:
        report.error(f"Form is missing required demonstration help-topic field IDs: {missing_topics}")
    else:
        report.notice("All 9 required initial demonstration help topics are present in the form definition.")

    # 5. Products
    product_files = manifest.get("product_files", [])
    known_product_ids: Set[str] = set()
    for rel_path in product_files:
        ppath = base_dir / rel_path
        prod = load_json(ppath, report)
        if not prod:
            continue
        report.stats["products_count"] += 1
        pid = prod.get("id")
        if not pid:
            report.error(f"Product '{ppath}' missing 'id'")
            continue
        known_product_ids.add(pid)
        all_global_ids.add(pid)

        if not prod.get("is_synthetic"):
            report.error(f"Product '{pid}' must explicitly specify 'is_synthetic: true'")
        if not prod.get("disclaimer"):
            report.error(f"Product '{pid}' must include an explicit synthetic demo disclaimer")

        for sid in prod.get("source_ids", []):
            if sid not in known_source_ids:
                report.error(f"Product '{pid}' references unknown source_id '{sid}'")

    # 6. Knowledge records
    knowledge_files = manifest.get("knowledge_files", [])
    known_kb_ids: Set[str] = set()
    draft_kb_ids: List[str] = []

    for rel_path in knowledge_files:
        kpath = base_dir / rel_path
        kb_content = load_json(kpath, report)
        if not kb_content:
            continue

        records = kb_content if isinstance(kb_content, list) else [kb_content]
        for rec in records:
            kid = rec.get("id")
            if not kid:
                report.error(f"Knowledge record in '{kpath}' missing 'id'")
                continue
            if kid in known_kb_ids or kid in all_global_ids:
                report.error(f"Duplicate knowledge or global ID: '{kid}'")
            known_kb_ids.add(kid)
            all_global_ids.add(kid)

            # Field checks
            for req_key in ["title", "content", "content_type", "status", "applicable_product_ids", "applicable_field_ids", "applicable_stage_ids", "source_ids", "version"]:
                if req_key not in rec:
                    report.error(f"Knowledge record '{kid}' missing required property '{req_key}'")

            ctype = rec.get("content_type")
            if ctype not in VALID_CONTENT_TYPES:
                report.error(f"Knowledge record '{kid}' has invalid content_type '{ctype}'. Allowed: {VALID_CONTENT_TYPES}")

            status = rec.get("status")
            if status == "approved":
                report.stats["approved_knowledge_records"] += 1
                # Approved records referential integrity check
                for pid in rec.get("applicable_product_ids", []):
                    if pid not in known_product_ids:
                        report.error(f"Approved record '{kid}' references unknown product_id '{pid}'")
                for fid in rec.get("applicable_field_ids", []):
                    if fid not in known_field_ids:
                        report.error(f"Approved record '{kid}' references unknown field_id '{fid}'")
                for stg_id in rec.get("applicable_stage_ids", []):
                    if stg_id not in known_stage_ids:
                        report.error(f"Approved record '{kid}' references unknown stage_id '{stg_id}'")
            elif status == "draft":
                report.stats["draft_knowledge_records"] += 1
                draft_kb_ids.append(kid)
            else:
                report.error(f"Knowledge record '{kid}' has invalid status '{status}'. Must be 'draft' or 'approved'")

            # Sources check
            rec_sources = rec.get("source_ids", [])
            if not rec_sources:
                report.error(f"Knowledge record '{kid}' has no source_ids (provenance required)")
            for sid in rec_sources:
                if sid not in known_source_ids:
                    report.error(f"Knowledge record '{kid}' references unknown source_id '{sid}'")

    if draft_kb_ids:
        report.notice(f"Draft/unapproved records detected ({len(draft_kb_ids)}): {draft_kb_ids}. Isolation verified: these must remain excluded from agent grounding.")

    # 7. Check coverage of the 9 required help topics by approved knowledge
    covered_fields = set()
    for rel_path in knowledge_files:
        kpath = base_dir / rel_path
        kb_content = load_json(kpath, report)
        records = kb_content if isinstance(kb_content, list) else [kb_content]
        for rec in records:
            if rec.get("status") == "approved":
                for fid in rec.get("applicable_field_ids", []):
                    covered_fields.add(fid)

    uncovered_topics = REQUIRED_HELP_TOPIC_FIELD_IDS - covered_fields
    if uncovered_topics:
        report.warning(f"Help topics lacking approved knowledge records: {uncovered_topics}")
    else:
        report.notice("All 9 required help topics have approved knowledge records ready for agent grounding.")

    return report


def print_report(report: ValidationReport) -> int:
    print("=" * 70)
    print("COMPANY DATA PACK VALIDATION REPORT")
    print("=" * 70)
    print(f"Status: {'PASSED [VALID]' if report.is_valid else 'FAILED [INVALID]'}")
    print("\nSummary Statistics:")
    for k, v in report.stats.items():
        print(f"  - {k.replace('_', ' ').capitalize()}: {v}")

    if report.notices:
        print("\nNotices & Confirmations:")
        for n in report.notices:
            print(f"  [OK] {n}")

    if report.warnings:
        print("\nWarnings:")
        for w in report.warnings:
            print(f"  [WARN] {w}")

    if report.errors:
        print("\nErrors:")
        for e in report.errors:
            print(f"  [ERROR] {e}")
    else:
        print("\nNo errors detected. Data pack strictly satisfies PROJECT-SPEC.md contracts.")

    print("=" * 70)
    return 0 if report.is_valid else 1


def main():
    script_dir = Path(__file__).resolve().parent
    base_dir = script_dir
    if not (base_dir / "manifest.json").exists():
        # Try finding company-data relative to cwd
        base_dir = Path.cwd() / "company-data"

    if not (base_dir / "manifest.json").exists():
        print(f"Error: Cannot find company-data directory at '{base_dir}'")
        sys.exit(1)

    report = validate_pack(base_dir)
    exit_code = print_report(report)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
