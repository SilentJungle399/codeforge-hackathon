"""Read the authoritative company-data pack directly from repository JSON."""

import json
from functools import lru_cache
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[3] / "company-data"


def _read_json(root: Path, relative_path: str):
    path = (root / relative_path).resolve()
    if root.resolve() not in path.parents or not path.is_file():
        raise ValueError(f"Company-data file missing or outside pack: {relative_path}")
    with path.open(encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def get_company_data() -> dict:
    """Load and cache forms, products, knowledge, and sources from the pack."""
    root = PACK_ROOT.resolve()
    manifest = _read_json(root, "manifest.json")
    if str(manifest.get("schema_version")) not in {"1.0", "1.0.0"}:
        raise ValueError("Unsupported company-data schema version")

    form_files = manifest.get("form_files", [])
    product_files = manifest.get("product_files", [])
    knowledge_files = manifest.get("knowledge_files", [])
    if len(form_files) != 1 or not product_files or not knowledge_files:
        raise ValueError("Company-data manifest must list a form, products, and knowledge")

    form = _read_json(root, form_files[0])
    products = [_read_json(root, path) for path in product_files]
    knowledge = []
    for path in knowledge_files:
        records = _read_json(root, path)
        knowledge.extend(records if isinstance(records, list) else [records])
    sources = _read_json(root, manifest.get("sources_file", "sources.json"))

    return {
        "form": form,
        "products": {product["id"]: product for product in products},
        "knowledge": knowledge,
        "sources": {source["id"]: source for source in sources},
    }
