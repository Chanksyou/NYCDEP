"""Dynamic NYC Local Law 35 / LL 188 / LL 195 Model Card builder for the Trust Drawer."""

from __future__ import annotations

from pathlib import Path

from dep_contracts import EvalSummary, LL35ModelCard

from services.geodata import GeoDataClient
from services.knowledge_ai import DEPSynthesizer

ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_EVAL_SUMMARY_PATH = ROOT_DIR / "governance" / "eval_summary.json"


def _load_eval_summary(path: Path) -> EvalSummary | None:
    if not path.exists():
        return None
    try:
        return EvalSummary.model_validate_json(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def build_ll35_model_card(
    geodata: GeoDataClient,
    synthesizer: DEPSynthesizer,
    eval_summary_path: Path | None = None,
) -> LL35ModelCard:
    """Build live LL35ModelCard enriched with ADR-002 cache stats and latest eval results."""
    cache_stats = geodata.cache.stats()
    summary_path = eval_summary_path or DEFAULT_EVAL_SUMMARY_PATH
    eval_summary = _load_eval_summary(summary_path)

    cache_note = (
        f"ADR-002 3-tier cache active ({cache_stats['backend']}, "
        f"entries={cache_stats['total_entries']}, hit_rate={cache_stats['hit_rate']:.0%}, "
        f"mode={geodata.mode})."
    )

    return LL35ModelCard(
        tool_name="MyBlock DEP — Address-Aware NYC DEP Civic Intelligence Platform",
        target_agency="NYC Department of Environmental Protection (DEP)",
        material_public_impact=True,
        purpose=(
            "Provide NYC residents, building owners, and contractors with address-level DEP "
            "environmental telemetry, 100% deterministic statutory/eligibility calculators, and "
            "citation-locked multilingual policy answers aligned with NYC Local Law 30 and 35."
        ),
        computational_architecture=(
            "Three-layer separation of Facts (NYC GeoSearch v2 + Socrata SODA with SQLite WAL "
            "3-tier SWR cache), Law (100% deterministic Python rules_engine with zero LLM calls), "
            f"and Language (SQLite FTS5 BM25 RAG + post-generation citation verifier). {cache_note}"
        ),
        model_provider=synthesizer.provider.provider_name,
        open_weight_compatible=True,
        us_data_residency=True,
        pii_stored=False,
        data_sources=[
            "NYC Planning GeoSearch v2 (geosearch.planninglabs.nyc)",
            "NYC PLUTO (64uk-42ks)",
            "DEP Lead Service Line Coordinates (jqfp-uff7)",
            "DEP Distribution Water Quality (bkwf-xfky)",
            "NYCDEP Citywide Catch Basins (2w2g-fk3i)",
            "DEP Green Infrastructure Point Layer (df32-vzax)",
            "DEP Citywide Outfalls (8rjn-kpsh)",
            "DEP Water & Sewer Permits (hphy-6g7m)",
            "NYC 311 DEP Service Requests (erm2-nwe9)",
            "FloodNet NYC Sensor Metadata & Events (kb2e-tjy3 / aq7i-eu5q)",
            f"Curated NYC DEP Policy Corpus ({synthesizer.retriever.doc_count} official sources, "
            f"{synthesizer.retriever.chunk_count} indexed sections)",
        ],
        corpus_last_verified=synthesizer.retriever.corpus_last_verified,
        human_oversight_policy=(
            "MyBlock DEP is an informational decision-support tool and never makes binding "
            "benefit approvals, legal determinations, or enforcement rulings. All final "
            "determinations are made by NYC DEP, NYC DOF, or NYC HRA staff."
        ),
        known_limitations=[
            "Lead service line records may be listed as Unknown or Predictive Model and require "
            "physical verification; free LSL replacement outside DDC street digs requires an "
            "official DEP outreach postcard/flyer.",
            "FloodNet sensors measure standing water depth directly beneath each sensor; nearby "
            "street low points or basements may pool deeper.",
            "Residential neighbor noise (NYPD), rent stabilization/heat (HPD/DHCR), and DOB "
            "structural zoning are strictly out of scope and refused with 311 handoff.",
        ],
        modification_history=[
            "2026-12-30: Initial Stage 1 release with frozen dep_contracts v0.1, ADR-002 SQLite "
            "WAL cache, deterministic 2026 DEP rules engine, and Anti-MyCity citation verifier.",
            f"Live Telemetry: {cache_note}",
        ],
        latest_eval_summary=eval_summary,
    )
