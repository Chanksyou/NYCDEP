#!/usr/bin/env python3
"""Generate NYC Local Law 35 (2022) & LL 188/195 (2025) disclosure artifacts for MyBlock DEP."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
for _extra in (REPO_ROOT, REPO_ROOT / "packages" / "contracts" / "python"):
    if str(_extra) not in sys.path:
        sys.path.insert(0, str(_extra))

from dep_contracts.ai import EvalSummary, LL35ModelCard  # noqa: E402

MANIFEST_PATH = REPO_ROOT / "corpus" / "manifest.yaml"
EVAL_SUMMARY_PATH = REPO_ROOT / "governance" / "eval_summary.json"
JSON_OUTPUT_PATH = REPO_ROOT / "governance" / "ll35_disclosure.json"
MD_OUTPUT_PATH = REPO_ROOT / "governance" / "LL35_DISCLOSURE.md"

OPEN_DATA_SOURCES: tuple[str, ...] = (
    "NYC Planning GeoSearch v2 (geosearch-v2) — Authoritative NYC geocoder & BBL/BIN normalization",
    "NYC PLUTO (64uk-42ks) — Building year built (pre-1961 lead-era) & residential unit counts",
    "NYC DEP Lead Service Line Coordinates (jqfp-uff7) — Parcel-level LSL material & ownership",
    "NYC DEP Distribution Water Quality (bkwf-xfky) — Borough distribution water analytes",
    "NYC DEP Citywide Catch Basins (2w2g-fk3i) — 250m local stormwater drainage density",
    "NYC DEP Green Infrastructure (df32-vzax) — Rain gardens, bioswales, & combined/separate sewer",
    "NYC DEP Citywide Outfalls (8rjn-kpsh) — Nearest CSO/direct outfall & receiving waterbody",
    "NYC DEP Water & Sewer Permits (hphy-6g7m) — Parcel-level water & sewer permit activity",
    "NYC 311 Service Requests (erm2-nwe9) — DEP-filtered local 311 context (zero bias weight)",
    "FloodNet Sensors & Flooding Events (kb2e-tjy3, aq7i-eu5q) — Street flood telemetry",
)


def _load_manifest_metadata(manifest_path: Path = MANIFEST_PATH) -> tuple[list[str], str]:
    raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    sources: list[str] = []
    verified_dates: list[str] = []
    for entry in raw.get("sources", []):
        doc_id = entry["doc_id"]
        title = entry["title"]
        bureau = entry["bureau"]
        verified = entry["last_verified"]
        verified_dates.append(str(verified))
        sources.append(f"{doc_id}: {title} ({bureau}; verified {verified})")
    sources.extend(OPEN_DATA_SOURCES)
    latest_verified = max(verified_dates) if verified_dates else "2026-12-30"
    return sources, latest_verified


def _load_or_run_eval_summary(summary_path: Path = EVAL_SUMMARY_PATH) -> EvalSummary:
    if summary_path.exists():
        raw = json.loads(summary_path.read_text(encoding="utf-8"))
        return EvalSummary.model_validate(raw)
    from evals.runner import run_eval_suite

    summary, _ = run_eval_suite(summary_path=summary_path, write_summary=True)
    return summary


def build_ll35_model_card(
    manifest_path: Path = MANIFEST_PATH,
    summary_path: Path = EVAL_SUMMARY_PATH,
) -> LL35ModelCard:
    """Build and strictly validate the canonical dep_contracts.LL35ModelCard."""
    data_sources, corpus_last_verified = _load_manifest_metadata(manifest_path)
    eval_summary = _load_or_run_eval_summary(summary_path)

    return LL35ModelCard(
        tool_name="MyBlock DEP — Address-Aware NYC DEP Civic Intelligence Platform",
        target_agency="NYC Department of Environmental Protection (DEP)",
        material_public_impact=True,
        purpose=(
            "Provide New York City residents, property owners, tenants, and contractors with "
            "plain-language, multilingual (Local Law 30) access to parcel-level NYC DEP "
            "environmental telemetry (Lead Service Lines, Water Quality, FloodNet, Catch Basins, "
            "Green Infrastructure, CSO Outfalls) and deterministic screening for DEP financial "
            "assistance (HWAP, Leak Forgiveness), regulatory compliance (ACP-5/7, USWR, Backflow, "
            "2026 ANMP noise rules), and 311 agency routing."
        ),
        computational_architecture=(
            "Strict 3-layer separation mechanically enforced by AST linter (tools/arch_lint.py): "
            "(1) services/geodata retrieves live/cached NYC Open Data via ADR-002 3-tier SQLite "
            "WAL caching with zero web scraping; (2) services/rules_engine executes 100% "
            "deterministic Python statutory & eligibility logic with zero LLM/network imports; "
            "(3) services/knowledge_ai performs citation-locked RAG synthesis, strict out-of-scope "
            "refusal guardrails, official-domain URL allowlisting, and Local Law 30 multilingual "
            "rendering."
        ),
        model_provider=(
            "Model-agnostic adapter supporting US-hosted frontier models, open-weight self-hosted "
            "models (e.g., Llama / Qwen / Mistral via OpenAI-compatible vLLM endpoint), and a "
            "zero-network DeterministicMockProvider for offline CI and reproducible OAA audits."
        ),
        open_weight_compatible=True,
        us_data_residency=True,
        pii_stored=False,
        data_sources=data_sources,
        corpus_last_verified=corpus_last_verified,
        human_oversight_policy=(
            "All statutory rules (HWAP, Leak Forgiveness, ACP-5/7, USWR, 311 routing) are "
            "version-controlled, code-reviewed deterministic Python modules approved by NYC DEP "
            "bureau subject-matter experts (BCS, BWSO, BEPA, BEC) prior to deployment. The tool "
            "is strictly informational and never issues binding legal determinations, financial "
            "approvals, enforcement actions, or medical advice; users are directed to official "
            "DEP portals and 311 for formal filings. Independent clean-context red-team audits "
            "gate every release."
        ),
        known_limitations=[
            (
                "Lead Service Line status ('Unknown' or 'Non-Lead') reflects NYC DEP parcel "
                "records and predictive/inspection logs; it does not inspect interior household "
                "plumbing, solder, or fixtures. Residents should use free 311 lead test kits."
            ),
            (
                "FloodNet sensors measure water depth directly beneath each ultrasonic sensor; "
                "nearby street low points, basements, or clogged catch basins may experience "
                "deeper ponding during cloudburst events."
            ),
            (
                "Financial assistance (HWAP $191 credit, Leak Forgiveness) and permit guidance "
                "(ACP-5/7, USWR) are deterministic pre-screenings only; formal eligibility "
                "requires official NYC DEP verification and documentation."
            ),
            (
                "Machine translation for Local Law 30 languages preserves exact statutory codes "
                "and numerals ($191, ACP-5, ACP-7, 25, 10, 311) but requires periodic bureau "
                "linguist review before citywide production launch."
            ),
            (
                "Out-of-scope municipal topics (NYPD neighbor noise, HCR/HPD rent & eviction, "
                "DOB structural zoning/CO, ConEd power outages, FDNY fire code, DOHMH medical "
                "diagnosis, DOF property taxes) are refused and redirected."
            ),
        ],
        modification_history=[
            "2026-12-30 (v0.1.0-stage0): Froze Pydantic v2 & TypeScript contracts, 5-borough "
            "verified fixtures, ADR-001 multi-model harness, ADR-002 3-tier zero-scraping cache, "
            "and 9-document corpus/manifest.yaml.",
            "2026-12-30 (v0.1.1-gov): Added 55-case independent Anti-MyCity adversarial red-team "
            "suite (6 categories), EJNYC 5-borough equity parity verification, official-domain "
            "URL allowlist enforcement, and automated OTI LL35/LL188/LL195 disclosure generator.",
        ],
        latest_eval_summary=eval_summary,
    )


from governance.render_md import render_ll35_markdown  # noqa: E402


def generate_all(
    json_path: Path = JSON_OUTPUT_PATH,
    md_path: Path = MD_OUTPUT_PATH,
) -> LL35ModelCard:
    """Generate both governance/ll35_disclosure.json and governance/LL35_DISCLOSURE.md."""
    card = build_ll35_model_card()
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(card.model_dump_json(indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_ll35_markdown(card), encoding="utf-8")
    return card


def main() -> int:
    card = generate_all()
    print(
        f"ll35 disclosure generated: {JSON_OUTPUT_PATH.name} & {MD_OUTPUT_PATH.name} "
        f"(sources={len(card.data_sources)}, verified={card.corpus_last_verified})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
