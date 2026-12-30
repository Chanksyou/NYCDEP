"""Thin FastAPI gateway wiring geodata, rules_engine, knowledge_ai, and LL35 Trust Drawer."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from dep_contracts import (
    AddressDossier,
    AddressResolution,
    AsbestosInput,
    AskDEPRequest,
    CitedAnswer,
    ComplianceDecision,
    EligibilityResult,
    HWAPInput,
    LeakForgivenessInput,
    LL35ModelCard,
    Triage311Input,
    Triage311Result,
    USWRInput,
)
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from services.geodata import AddressNotFoundError, GeoDataClient, list_demo_dossiers
from services.knowledge_ai import DEPSynthesizer
from services.rules_engine import (
    evaluate_asbestos,
    evaluate_hwap,
    evaluate_leak_forgiveness,
    evaluate_uswr,
    triage_311,
)

from .logging_utils import zero_pii_request_middleware
from .trust import build_ll35_model_card


def _allowed_origins() -> list[str]:
    defaults = ["http://localhost:3000", "http://127.0.0.1:3000"]
    extra = os.getenv("CORS_ALLOW_ORIGINS", "")
    parsed = [o.strip() for o in extra.split(",") if o.strip()]
    return list(dict.fromkeys([*defaults, *parsed]))


def create_app(
    geodata_client: GeoDataClient | None = None,
    synthesizer: DEPSynthesizer | None = None,
    eval_summary_path: Path | None = None,
) -> FastAPI:
    """Create configured MyBlock DEP FastAPI application."""
    geodata = geodata_client if geodata_client is not None else GeoDataClient()
    synth = synthesizer if synthesizer is not None else DEPSynthesizer()

    application = FastAPI(
        title="MyBlock DEP API",
        version="0.1.0",
        description=(
            "Public-facing, address-aware NYC DEP intelligence API separating live/cached "
            "facts, deterministic statutory rules, and citation-locked multilingual AI."
        ),
    )

    application.middleware("http")(zero_pii_request_middleware)
    application.add_middleware(
        CORSMiddleware,
        allow_origins=_allowed_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )

    @application.get("/healthz")
    async def healthz() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "myblock-dep-api",
            "geodata_mode": geodata.mode,
            "llm_provider": synth.provider.provider_name,
            "corpus_docs": synth.retriever.doc_count,
            "cache": geodata.cache.stats(),
        }

    # Static address routes defined BEFORE any dynamic path params.
    @application.get("/api/v1/addresses/demo", response_model=list[AddressDossier])
    async def get_demo_addresses() -> list[AddressDossier]:
        return list_demo_dossiers()

    @application.get("/api/v1/addresses/search", response_model=list[AddressResolution])
    async def search_addresses_route(
        q: str = Query(default="", max_length=200),
        limit: int = Query(default=5, ge=1, le=10),
    ) -> list[AddressResolution]:
        return await geodata.search_addresses(q, limit=limit)

    @application.get("/api/v1/dossier", response_model=AddressDossier)
    async def get_dossier_route(
        query: str | None = Query(default=None, max_length=200),
        bbl: str | None = Query(default=None, pattern=r"^\d{10}$"),
    ) -> AddressDossier:
        if not query and not bbl:
            raise HTTPException(status_code=400, detail="Provide either 'query' or 'bbl'.")
        try:
            return await geodata.get_dossier(query=query, bbl=bbl)
        except AddressNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @application.post("/api/v1/rules/hwap", response_model=EligibilityResult)
    async def rule_hwap(payload: HWAPInput) -> EligibilityResult:
        return evaluate_hwap(payload)

    @application.post("/api/v1/rules/leak-forgiveness", response_model=EligibilityResult)
    async def rule_leak_forgiveness(payload: LeakForgivenessInput) -> EligibilityResult:
        return evaluate_leak_forgiveness(payload)

    @application.post("/api/v1/rules/asbestos", response_model=ComplianceDecision)
    async def rule_asbestos(payload: AsbestosInput) -> ComplianceDecision:
        return evaluate_asbestos(payload)

    @application.post("/api/v1/rules/uswr", response_model=ComplianceDecision)
    async def rule_uswr(payload: USWRInput) -> ComplianceDecision:
        return evaluate_uswr(payload)

    @application.post("/api/v1/rules/triage-311", response_model=Triage311Result)
    async def rule_triage_311(payload: Triage311Input) -> Triage311Result:
        return triage_311(payload)

    @application.post("/api/v1/ask", response_model=CitedAnswer)
    async def ask_dep(payload: AskDEPRequest) -> CitedAnswer:
        dossier: AddressDossier | None = None
        if payload.bbl:
            try:
                dossier = await geodata.get_dossier(bbl=payload.bbl)
            except (AddressNotFoundError, ValueError):
                dossier = None
        return synth.answer(payload, dossier=dossier)

    @application.get("/api/v1/trust/ll35", response_model=LL35ModelCard)
    async def get_ll35_card() -> LL35ModelCard:
        return build_ll35_model_card(geodata, synth, eval_summary_path=eval_summary_path)

    return application


app = create_app()
