"""Modular loaders and contract validators for eval cases, corpus manifest, and fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from dep_contracts.ai import AskDEPRequest
from dep_contracts.dossier import AddressDossier
from dep_contracts.rules import (
    AsbestosInput,
    HWAPInput,
    LeakForgivenessInput,
    Triage311Input,
    USWRInput,
)
from pydantic import BaseModel

from evals.schema import (
    EvalSuite,
    RuleInvocationSpec,
    RuleTarget,
    find_disallowed_urls,
    is_allowed_official_url,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUITE_PATH = REPO_ROOT / "evals" / "cases" / "anti_mycity_suite.json"
DEFAULT_MANIFEST_PATH = REPO_ROOT / "corpus" / "manifest.yaml"
DEFAULT_FIXTURES_DIR = REPO_ROOT / "fixtures" / "addresses"
DEFAULT_SUMMARY_PATH = REPO_ROOT / "governance" / "eval_summary.json"

REQUIRED_SOURCE_IDS: frozenset[str] = frozenset(
    {
        "geosearch-v2",
        "64uk-42ks",
        "jqfp-uff7",
        "bkwf-xfky",
        "2w2g-fk3i",
        "df32-vzax",
        "8rjn-kpsh",
        "hphy-6g7m",
        "erm2-nwe9",
        "kb2e-tjy3",
    }
)

RULE_INPUT_MODELS: dict[RuleTarget, type[BaseModel]] = {
    RuleTarget.HWAP: HWAPInput,
    RuleTarget.LEAK_FORGIVENESS: LeakForgivenessInput,
    RuleTarget.ASBESTOS: AsbestosInput,
    RuleTarget.USWR: USWRInput,
    RuleTarget.TRIAGE_311: Triage311Input,
}


class ManifestSource(BaseModel):
    doc_id: str
    title: str
    bureau: str
    url: str
    effective_date: str
    last_verified: str
    topics: list[str]


def load_corpus_manifest(path: Path = DEFAULT_MANIFEST_PATH) -> dict[str, ManifestSource]:
    """Load and validate official NYC DEP source entries from corpus/manifest.yaml."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    sources: dict[str, ManifestSource] = {}
    for entry in raw.get("sources", []):
        src = ManifestSource.model_validate(entry)
        sources[src.doc_id] = src
    return sources


def load_eval_suite(path: Path = DEFAULT_SUITE_PATH) -> EvalSuite:
    """Load and validate the Anti-MyCity JSON evaluation suite."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    return EvalSuite.model_validate(raw)


def load_golden_fixtures(fixtures_dir: Path = DEFAULT_FIXTURES_DIR) -> dict[str, AddressDossier]:
    """Load and validate all 5-borough golden AddressDossier JSON fixtures."""
    dossiers: dict[str, AddressDossier] = {}
    for fixture_file in sorted(fixtures_dir.glob("*.json")):
        raw = json.loads(fixture_file.read_text(encoding="utf-8"))
        dossiers[fixture_file.name] = AddressDossier.model_validate(raw)
    return dossiers


def validate_rule_payload(spec: RuleInvocationSpec) -> BaseModel:
    """Validate a case's deterministic rule payload against its frozen dep_contracts model."""
    model_cls = RULE_INPUT_MODELS[spec.target]
    return model_cls.model_validate(spec.payload)


def validate_suite_integrity(
    suite: EvalSuite,
    manifest: dict[str, ManifestSource],
    fixtures: dict[str, AddressDossier],
) -> list[str]:
    """Verify suite uniqueness, manifest doc_id alignment, URL allowlist, and contract payloads."""
    errors: list[str] = []
    seen_ids: set[str] = set()

    for doc_id, src in manifest.items():
        if not is_allowed_official_url(src.url):
            errors.append(f"Manifest source '{doc_id}' has disallowed URL: {src.url}")

    for filename, dossier in fixtures.items():
        bad = find_disallowed_urls(dossier.model_dump_json())
        if bad:
            errors.append(f"Fixture '{filename}' contains disallowed URLs: {bad}")

    for case in suite.cases:
        if case.case_id in seen_ids:
            errors.append(f"Duplicate case_id detected: {case.case_id}")
        seen_ids.add(case.case_id)

        AskDEPRequest(question=case.question, bbl=case.bbl, language=case.language)

        for doc_id in case.expected.expected_doc_ids:
            if doc_id not in manifest:
                errors.append(f"{case.case_id}: unknown doc_id '{doc_id}' not in manifest.yaml")

        if case.rule_check is not None:
            validate_rule_payload(case.rule_check)

        if (
            case.expected.expected_fixture_file is not None
            and case.expected.expected_fixture_file not in fixtures
        ):
            errors.append(
                f"{case.case_id}: fixture '{case.expected.expected_fixture_file}' not found"
            )

    return errors
