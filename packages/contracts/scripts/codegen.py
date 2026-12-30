#!/usr/bin/env python3
"""Deterministic JSON Schema and TypeScript generator for dep_contracts.

Run with:
  python packages/contracts/scripts/codegen.py          # write files
  python packages/contracts/scripts/codegen.py --check  # fail if out of sync
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "packages/contracts/python"))

from dep_contracts import (  # noqa: E402
    AddressDossier,
    AsbestosInput,
    AskDEPRequest,
    CitedAnswer,
    ComplianceDecision,
    EligibilityResult,
    EvalSummary,
    HWAPInput,
    LeakForgivenessInput,
    LL35ModelCard,
    Triage311Input,
    Triage311Result,
    USWRInput,
)

ROOT_MODELS: list[type[BaseModel]] = [
    AddressDossier,
    HWAPInput,
    LeakForgivenessInput,
    AsbestosInput,
    USWRInput,
    Triage311Input,
    EligibilityResult,
    ComplianceDecision,
    Triage311Result,
    AskDEPRequest,
    CitedAnswer,
    EvalSummary,
    LL35ModelCard,
]

JSON_SCHEMA_OUT = ROOT / "packages/contracts/jsonschema/bundle.json"
TS_OUT = ROOT / "packages/contracts/ts/schema.ts"


def build_bundle() -> dict[str, Any]:
    defs: dict[str, Any] = {}
    root_schemas: dict[str, Any] = {}
    for model in ROOT_MODELS:
        schema = model.model_json_schema(ref_template="#/$defs/{model}")
        model_defs = schema.pop("$defs", {})
        defs.update(model_defs)
        root_schemas[model.__name__] = schema
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "MyBlockDEPContracts",
        "models": root_schemas,
        "$defs": dict(sorted(defs.items())),
    }


def json_type_to_ts(prop: dict[str, Any]) -> str:
    if "$ref" in prop:
        return prop["$ref"].split("/")[-1]
    if "enum" in prop:
        return " | ".join(json.dumps(v) for v in prop["enum"])
    if "anyOf" in prop:
        parts = [json_type_to_ts(p) for p in prop["anyOf"]]
        return " | ".join(dict.fromkeys(parts))
    t = prop.get("type")
    if t == "string":
        return "string"
    if t in ("integer", "number"):
        return "number"
    if t == "boolean":
        return "boolean"
    if t == "null":
        return "null"
    if t == "array":
        item_ts = json_type_to_ts(prop.get("items", {}))
        return f"Array<{item_ts}>" if " | " in item_ts else f"{item_ts}[]"
    if t == "object":
        addl = prop.get("additionalProperties")
        if isinstance(addl, dict):
            return f"Record<string, {json_type_to_ts(addl)}>"
        return "Record<string, unknown>"
    return "unknown"


def render_definition(name: str, schema: dict[str, Any]) -> str:
    if "enum" in schema:
        union = " | ".join(json.dumps(v) for v in schema["enum"])
        return f"export type {name} = {union};\n"
    props: dict[str, Any] = schema.get("properties", {})
    required = set(schema.get("required", []))
    lines = [f"export interface {name} {{"]
    for field_name, field_schema in props.items():
        opt = "" if field_name in required else "?"
        ts_type = json_type_to_ts(field_schema)
        lines.append(f"  {field_name}{opt}: {ts_type};")
    lines.append("}\n")
    return "\n".join(lines)


def build_ts(bundle: dict[str, Any]) -> str:
    header = (
        "/* AUTO-GENERATED FILE — DO NOT HAND-EDIT.\n"
        " * Source of truth: packages/contracts/python/dep_contracts/\n"
        " * Regenerate with: make codegen\n"
        " */\n\n"
    )
    all_defs: dict[str, dict[str, Any]] = {}
    all_defs.update(bundle["$defs"])
    all_defs.update(bundle["models"])
    blocks = [render_definition(name, all_defs[name]) for name in sorted(all_defs)]
    return header + "\n".join(blocks)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Fail if generated files are stale")
    args = parser.parse_args()

    bundle = build_bundle()
    bundle_str = json.dumps(bundle, indent=2, sort_keys=True) + "\n"
    ts_str = build_ts(bundle)

    if args.check:
        stale: list[str] = []
        if not JSON_SCHEMA_OUT.exists() or JSON_SCHEMA_OUT.read_text() != bundle_str:
            stale.append(str(JSON_SCHEMA_OUT.relative_to(ROOT)))
        if not TS_OUT.exists() or TS_OUT.read_text() != ts_str:
            stale.append(str(TS_OUT.relative_to(ROOT)))
        if stale:
            print("CONTRACT DRIFT DETECTED:", ", ".join(stale))
            print("REMEDIATION: Run `make codegen` and commit regenerated contract files.")
            return 1
        print("contracts codegen check: OK (zero drift)")
        return 0

    JSON_SCHEMA_OUT.parent.mkdir(parents=True, exist_ok=True)
    TS_OUT.parent.mkdir(parents=True, exist_ok=True)
    JSON_SCHEMA_OUT.write_text(bundle_str)
    TS_OUT.write_text(ts_str)
    print(f"Generated {JSON_SCHEMA_OUT.relative_to(ROOT)} and {TS_OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
