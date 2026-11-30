"""Validate and asynchronously import a canonical company-data pack."""

import argparse
import asyncio
import json
from pathlib import Path
from typing import Any

from .db import AsyncSessionLocal
from .models import FormDefinition, KnowledgeRecord, ProductRecord, SourceRecord

SUPPORTED_SCHEMA_VERSIONS = {"1.0", "1.0.0"}
DEFAULT_PACK_ROOT = Path(__file__).resolve().parents[3] / "company-data"
REQUIRED_ASSISTED_FIELDS = {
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
REQUIRED_KNOWLEDGE_FIELDS = {
    "id",
    "title",
    "content",
    "content_type",
    "status",
    "applicable_product_ids",
    "applicable_field_ids",
    "applicable_stage_ids",
    "source_ids",
    "version",
}
SUPPORTED_INPUT_TYPES = {
    "text",
    "textarea",
    "number",
    "select",
    "radio",
    "checkbox",
    "date",
    "composite",
}
SOURCE_PROVENANCE_TYPES = {
    "official_public_source",
    "synthetic_demo_data",
    "team_authored",
}


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def validate_pack(root: Path) -> tuple:
    manifest = read_json(root / "manifest.json")
    _validate_manifest(root, manifest)

    company = read_json(root / manifest.get("company_file", "company.json"))
    _validate_company(company)

    # Accept both the PROJECT-SPEC pack manifest and the earlier flat `files`
    # inventory used by the API's initial fixtures.
    if "files" in manifest:
        files = manifest["files"]
        form_files = _files_with_prefix(files, "forms/")
        product_files = _files_with_prefix(files, "products/")
        knowledge_files = _files_with_prefix(files, "knowledge/")
        source_file = "sources.json"
    else:
        form_files = manifest.get("form_files", [])
        product_files = manifest.get("product_files", [])
        knowledge_files = manifest.get("knowledge_files", [])
        source_file = manifest.get("sources_file", "sources.json")
    form_paths = [root / name for name in form_files]
    product_paths = [root / name for name in product_files]
    knowledge_paths = [root / name for name in knowledge_files]
    source_path = root / source_file
    if len(form_paths) != 1 or not product_paths or not source_path.is_file():
        raise ValueError("Manifest must list form, product, and sources files")

    form = read_json(form_paths[0])
    field_ids, stage_ids = _validate_form(form)

    products = [read_json(path) for path in product_paths]
    product_ids = _validate_products(products)

    sources = read_json(source_path)
    source_ids = _validate_sources(sources)
    for product in products:
        unknown_sources = set(product.get("source_ids", [])) - source_ids
        if unknown_sources:
            raise ValueError(
                f"Product {product['id']} references unknown sources: "
                + ", ".join(sorted(unknown_sources))
            )

    knowledge = _load_knowledge_records(knowledge_paths)
    _validate_knowledge(knowledge, source_ids, product_ids, field_ids, stage_ids)

    return manifest, company, form, products, knowledge, sources


def _validate_manifest(root: Path, manifest: dict) -> None:
    required_keys = {"schema_version", "data_version", "product_type"}
    missing_keys = required_keys - manifest.keys()
    if "files" not in manifest and not {
        "company_file", "sources_file", "form_files", "product_files", "knowledge_files"
    }.issubset(manifest):
        missing_keys.add("company-data file lists")
    if missing_keys:
        raise ValueError(f"Manifest missing: {', '.join(sorted(missing_keys))}")
    if str(manifest["schema_version"]) not in SUPPORTED_SCHEMA_VERSIONS:
        raise ValueError(
            f"Unsupported schema_version {manifest['schema_version']}; "
            f"expected one of {', '.join(sorted(SUPPORTED_SCHEMA_VERSIONS))}"
        )
    if manifest["product_type"] != "health_insurance":
        raise ValueError("Only health_insurance packs are supported")
    filenames = _manifest_files(manifest)
    if not filenames:
        raise ValueError("Manifest must list the company-data pack files")
    if manifest.get("company_file", "company.json") not in filenames:
        raise ValueError("Manifest must list its company file")

    for filename in filenames:
        file_path = (root / filename).resolve()
        if root.resolve() not in file_path.parents or not file_path.is_file():
            raise ValueError(f"Pack file missing or outside pack: {filename}")


def _validate_company(company: dict) -> None:
    if not (company.get("is_demo") is True or company.get("fictional") is True):
        raise ValueError("Company record must explicitly identify fictional/demo data")


def _manifest_files(manifest: dict) -> list[str]:
    if "files" in manifest:
        return manifest["files"]
    return list(dict.fromkeys([
        manifest.get("company_file", "company.json"),
        manifest.get("sources_file", "sources.json"),
        *manifest.get("form_files", []),
        *manifest.get("product_files", []),
        *manifest.get("knowledge_files", []),
    ]))


def _files_with_prefix(filenames: list[str], prefix: str) -> list[str]:
    return [filename for filename in filenames if filename.startswith(prefix)]


def _validate_form(form: dict) -> tuple[set[str], set[str]]:
    if not isinstance(form.get("stages"), list) or not isinstance(
        form.get("fields"), list
    ):
        raise ValueError("Form must contain stages[] and fields[]")

    stage_ids = {stage.get("id") for stage in form["stages"]}
    section_ids = {section.get("id") for section in form.get("sections", [])}
    field_ids: set[str] = set()
    for field in form["fields"]:
        _validate_form_field(field, stage_ids, section_ids, field_ids)

    missing_fields = REQUIRED_ASSISTED_FIELDS - field_ids
    if missing_fields:
        raise ValueError(
            "Form missing agreed assisted fields: "
            + ", ".join(sorted(missing_fields))
        )
    return field_ids, stage_ids


def _validate_form_field(
    field: dict,
    stage_ids: set[str],
    section_ids: set[str],
    known_field_ids: set[str],
) -> None:
    required_keys = (
        "id",
        "stage_id",
        "section_id",
        "label",
        "description",
        "input_type",
        "options",
        "required",
        "assistance_enabled",
    )
    for key in required_keys:
        if key not in field:
            raise ValueError(f"Form field missing {key}: {field.get('id', '<unknown>')}")

    field_id = field["id"]
    if field_id in known_field_ids:
        raise ValueError(f"Duplicate form field: {field_id}")
    if field["stage_id"] not in stage_ids:
        raise ValueError(f"Unknown stage for form field: {field_id}")
    if section_ids and field["section_id"] not in section_ids:
        raise ValueError(f"Unknown section for form field: {field_id}")
    if field["input_type"] not in SUPPORTED_INPUT_TYPES:
        raise ValueError(f"Unsupported input_type for form field: {field_id}")
    if not isinstance(field["options"], list):
        raise ValueError(f"Options must be an array for form field: {field_id}")
    if not isinstance(field["required"], bool) or not isinstance(
        field["assistance_enabled"], bool
    ):
        raise ValueError(f"Invalid required/assistance flags for form field: {field_id}")
    if field_id in REQUIRED_ASSISTED_FIELDS and not field["assistance_enabled"]:
        raise ValueError(f"Agreed field must be assistance-enabled: {field_id}")
    known_field_ids.add(field_id)


def _validate_products(products: list[dict]) -> set[str]:
    product_ids = {product.get("id") for product in products}
    if None in product_ids:
        raise ValueError("Every product requires an id")
    if len(product_ids) != len(products):
        raise ValueError("Duplicate product IDs")

    for product in products:
        if product.get("product_type") != "health_insurance":
            raise ValueError(f"Product {product['id']} must be health_insurance")
        if not (product.get("is_synthetic") is True or product.get("synthetic") is True):
            raise ValueError(f"Product {product['id']} must be explicitly marked synthetic/demo")
    return product_ids


def _validate_sources(sources: list[dict]) -> set[str]:
    if not isinstance(sources, list):
        raise ValueError("sources.json must be an array")

    source_ids = set()
    for source in sources:
        if (
            not source.get("id")
            or not source.get("title")
            or source.get("provenance_type") not in SOURCE_PROVENANCE_TYPES
        ):
            raise ValueError(
                "Source requires id, title, and a valid provenance_type: "
                f"{source.get('id', '<unknown>')}"
            )
        source_ids.add(source["id"])

    if len(source_ids) != len(sources):
        raise ValueError("Duplicate source IDs")
    return source_ids


def _load_knowledge_records(paths: list[Path]) -> list[dict]:
    records = []
    for path in paths:
        data = read_json(path)
        records.extend(data if isinstance(data, list) else [data])
    return records


def _validate_knowledge(
    records: list[dict],
    source_ids: set[str],
    product_ids: set[str],
    field_ids: set[str],
    stage_ids: set[str],
) -> None:
    known_record_ids = set()
    for record in records:
        missing_keys = REQUIRED_KNOWLEDGE_FIELDS - record.keys()
        if missing_keys:
            raise ValueError(
                f"Knowledge record missing {', '.join(sorted(missing_keys))}: "
                f"{record.get('id', '<unknown>')}"
            )
        if record["status"] not in {"draft", "approved"}:
            raise ValueError(f"Invalid knowledge status: {record['id']}")
        if record["id"] in known_record_ids:
            raise ValueError(f"Duplicate knowledge ID: {record['id']}")
        known_record_ids.add(record["id"])

        references = (
            ("source_ids", source_ids, "sources"),
            ("applicable_product_ids", product_ids, "products"),
            ("applicable_field_ids", field_ids, "fields"),
            ("applicable_stage_ids", stage_ids, "stages"),
        )
        for key, valid_ids, label in references:
            unknown_ids = set(record[key]) - valid_ids
            if unknown_ids:
                raise ValueError(
                    f"Knowledge record {record['id']} references unknown {label}"
                )


async def import_pack(root: Path) -> None:
    manifest, _company, form, products, knowledge, sources = validate_pack(root)

    async with AsyncSessionLocal.begin() as db:
        await db.merge(
            FormDefinition(
                id=form["form_id"],
                version=str(form.get("form_version", manifest["data_version"])),
                content=form,
            )
        )
        for product in products:
            await db.merge(ProductRecord(id=product["id"], content=product))
        for record in knowledge:
            await db.merge(
                KnowledgeRecord(
                    id=record["id"],
                    title=record["title"],
                    content=record["content"],
                    content_type=record["content_type"],
                    status=record["status"],
                    applicable_product_ids=record["applicable_product_ids"],
                    applicable_field_ids=record["applicable_field_ids"],
                    applicable_stage_ids=record["applicable_stage_ids"],
                    source_ids=record["source_ids"],
                    version=str(record["version"]),
                )
            )
        for source in sources:
            await db.merge(SourceRecord(id=source["id"], content=source))

    draft_count = sum(record["status"] != "approved" for record in knowledge)
    print(
        f"Imported form={form['form_id']}, products={len(products)}, "
        f"knowledge={len(knowledge)} ({draft_count} draft, excluded from grounding), "
        f"sources={len(sources)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", nargs="?", default=str(DEFAULT_PACK_ROOT))
    args = parser.parse_args()
    asyncio.run(import_pack(Path(args.pack).resolve()))


if __name__ == "__main__":
    main()
