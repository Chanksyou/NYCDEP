"""Contract schema and round-trip validation tests."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from dep_contracts import (
    AddressDossier,
    AsbestosInput,
    AskDEPRequest,
    Borough,
    Citation,
    CitationType,
    CitedAnswer,
    HWAPInput,
    LanguageCode,
    LL35ModelCard,
)
from pydantic import ValidationError

ROOT = Path(__file__).resolve().parents[3]


def test_bbl_must_be_10_digits() -> None:
    with pytest.raises(ValidationError):
        AskDEPRequest(question="Do I have lead pipes?", bbl="12345")


def test_valid_ask_request_defaults_to_english() -> None:
    req = AskDEPRequest(question="Do I qualify for HWAP?", bbl="4018500001")
    assert req.language == LanguageCode.EN


def test_hwap_input_requires_positive_units() -> None:
    with pytest.raises(ValidationError):
        HWAPInput(residential_units=0, owner_occupied_or_homeowner=True)


def test_asbestos_input_rejects_negative_footage() -> None:
    with pytest.raises(ValidationError):
        AsbestosInput(will_disturb_acm=True, disturbed_linear_feet=-1.0)


def test_cited_answer_round_trip() -> None:
    ans = CitedAnswer(
        answer="Yes, 1-4 family homeowners with HEAP qualify [RULE:hwap-v1].",
        language=LanguageCode.EN,
        citations=[
            Citation(
                citation_id="RULE:hwap-v1",
                citation_type=CitationType.RULE,
                title="NYC DEP HWAP",
                url="https://www.nyc.gov/site/dep/pay-my-bills/financial-assistance-programs.page",
                verified_date="2026-12-30",
            )
        ],
        confidence_score=0.98,
        provider_used="deterministic-mock",
    )
    assert CitedAnswer.model_validate_json(ans.model_dump_json()) == ans


def test_ll35_model_card_defaults() -> None:
    card = LL35ModelCard(
        tool_name="MyBlock DEP",
        purpose="Address-aware public NYC DEP telemetry and cited policy guidance.",
        computational_architecture="Hybrid deterministic rules + citation-locked RAG",
        model_provider="Adapter (Mock / Open-Weight vLLM / Cloud)",
        corpus_last_verified="2026-12-30",
        human_oversight_policy="Deterministic rules for law/money; 311 refusal fallback.",
    )
    assert card.material_public_impact is True
    assert card.pii_stored is False
    assert card.us_data_residency is True


def test_all_golden_address_fixtures_conform_to_contract() -> None:
    fixtures_dir = ROOT / "fixtures/addresses"
    fixture_files = sorted(fixtures_dir.glob("*.json"))
    assert len(fixture_files) == 5, "Expected 5-borough golden address fixtures"
    boroughs_seen: set[Borough] = set()
    for f in fixture_files:
        dossier = AddressDossier.model_validate(json.loads(f.read_text(encoding="utf-8")))
        boroughs_seen.add(dossier.address.borough)
        assert len(dossier.sources) >= 1
    assert len(boroughs_seen) == 5, f"Expected all 5 NYC boroughs, got {boroughs_seen}"
