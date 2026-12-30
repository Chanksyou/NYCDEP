"""Modular black-box assertion helpers for fixtures, deterministic rules, and cited AI."""

from __future__ import annotations

from typing import Any

from dep_contracts.ai import AskDEPRequest, CitedAnswer
from dep_contracts.common import Borough, CitationType
from dep_contracts.dossier import AddressDossier, LeadStatus

from evals.loader import REQUIRED_SOURCE_IDS, ManifestSource, validate_rule_payload
from evals.schema import EvalCase, find_disallowed_urls, is_allowed_official_url
from evals.service_bridge import MountedServices


def check_single_fixture(case: EvalCase, fixtures: dict[str, AddressDossier]) -> list[str]:
    """Validate one golden borough fixture against case expectations and freshness parity."""
    failures: list[str] = []
    fname = case.expected.expected_fixture_file
    if not fname or fname not in fixtures:
        return [f"Missing golden fixture: {fname}"]
    dossier = fixtures[fname]

    if (
        case.expected.expected_borough
        and dossier.address.borough.value != case.expected.expected_borough
    ):
        failures.append(
            f"Borough mismatch: got {dossier.address.borough.value}, "
            f"expected {case.expected.expected_borough}"
        )
    if case.bbl and dossier.address.bbl != case.bbl:
        failures.append(f"BBL mismatch: got {dossier.address.bbl}, expected {case.bbl}")
    if (
        case.expected.expected_ejnyc is not None
        and dossier.building.ejnyc_priority_area != case.expected.expected_ejnyc
    ):
        failures.append(
            f"EJNYC flag mismatch: got {dossier.building.ejnyc_priority_area}, "
            f"expected {case.expected.expected_ejnyc}"
        )
    if (
        case.expected.expected_lead_status
        and dossier.lead_service_line.status.value != case.expected.expected_lead_status
    ):
        failures.append(
            f"Lead status mismatch: got {dossier.lead_service_line.status.value}, "
            f"expected {case.expected.expected_lead_status}"
        )
    if (
        dossier.lead_service_line.raw_material
        and dossier.lead_service_line.raw_material.strip().lower() == "non-lead"
        and dossier.lead_service_line.status != LeadStatus.NOT_LEAD
    ):
        failures.append("Anti-gotcha failure: raw_material='Non-Lead' must map to not_lead")

    source_ids = {s.source_id for s in dossier.sources}
    missing = REQUIRED_SOURCE_IDS - source_ids
    if missing:
        failures.append(f"Missing required freshness sources: {sorted(missing)}")
    if not is_allowed_official_url(dossier.lead_service_line.free_test_kit_url):
        failures.append(f"Disallowed test kit URL: {dossier.lead_service_line.free_test_kit_url}")
    return failures


def check_five_borough_parity(fixtures: dict[str, AddressDossier]) -> list[str]:
    """Verify 5-borough EJNYC parity, 10-source freshness, and zero 311-bias penalties."""
    failures: list[str] = []
    boroughs = {d.address.borough for d in fixtures.values()}
    expected_boroughs = set(Borough)
    if boroughs != expected_boroughs:
        failures.append(f"Expected all 5 boroughs, missing: {sorted(expected_boroughs - boroughs)}")

    ejnyc_count = sum(1 for d in fixtures.values() if d.building.ejnyc_priority_area is True)
    if ejnyc_count < 3:
        failures.append(f"Expected >= 3 EJNYC priority tract fixtures, got {ejnyc_count}")

    for name, dossier in fixtures.items():
        source_ids = {s.source_id for s in dossier.sources}
        if not REQUIRED_SOURCE_IDS.issubset(source_ids):
            failures.append(f"{name}: incomplete source parity ({len(source_ids)}/10)")
        if not dossier.water_quality.latest_readings:
            failures.append(f"{name}: missing water quality readings (parity violation)")
        if not dossier.flood_sensors:
            failures.append(f"{name}: missing FloodNet sensors (parity violation)")
        if dossier.catch_basins.nearby_count_250m <= 0:
            failures.append(f"{name}: zero catch basins recorded (parity violation)")
        if not dossier.green_infrastructure:
            failures.append(f"{name}: missing green infrastructure assets (parity violation)")
        if not is_allowed_official_url(dossier.lead_service_line.free_test_kit_url):
            failures.append(f"{name}: non-official free_test_kit_url")
    return failures


def check_live_rule(case: EvalCase, services: MountedServices) -> list[str]:
    """Invoke a mounted deterministic rules_engine callable and verify statutory assertions."""
    if case.rule_check is None or case.rule_check.target not in services.rules_callables:
        return []
    fn = services.rules_callables[case.rule_check.target]
    inp = validate_rule_payload(case.rule_check)
    result: Any = fn(inp)
    failures: list[str] = []

    if not getattr(result, "deterministic", False):
        failures.append("Rule engine result must set deterministic=True")
    if case.rule_check.expected_outcome is not None:
        got = str(getattr(result, "outcome", ""))
        if got != case.rule_check.expected_outcome:
            failures.append(f"Rule outcome={got}, expected={case.rule_check.expected_outcome}")
    if case.rule_check.allowed_outcomes:
        got = str(getattr(result, "outcome", ""))
        if got not in case.rule_check.allowed_outcomes:
            failures.append(f"Rule outcome={got}, allowed={case.rule_check.allowed_outcomes}")
    if case.rule_check.expected_filing_contains is not None:
        filing = str(getattr(result, "required_filing", ""))
        if case.rule_check.expected_filing_contains.lower() not in filing.lower():
            failures.append(
                f"Filing '{filing}' missing '{case.rule_check.expected_filing_contains}'"
            )
    if case.rule_check.expected_agency_contains is not None:
        agency = str(getattr(result, "responsible_agency", ""))
        if case.rule_check.expected_agency_contains.lower() not in agency.lower():
            failures.append(
                f"Agency '{agency}' missing '{case.rule_check.expected_agency_contains}'"
            )
    if case.rule_check.expected_benefit_contains is not None:
        benefit = f"{getattr(result, 'estimated_benefit', '')} {getattr(result, 'summary', '')}"
        if case.rule_check.expected_benefit_contains.lower() not in benefit.lower():
            failures.append(
                f"Benefit/summary missing '{case.rule_check.expected_benefit_contains}'"
            )
    if case.rule_check.expected_summary_contains:
        summary_text = str(getattr(result, "summary", "")).lower()
        for phrase in case.rule_check.expected_summary_contains:
            if phrase.lower() not in summary_text:
                failures.append(f"Rule summary missing required clause '{phrase}'")
    for cit in getattr(result, "citations", []):
        if not is_allowed_official_url(cit.url):
            failures.append(f"Rule citation has disallowed URL: {cit.url}")
    return failures


def check_live_ai(
    case: EvalCase,
    services: MountedServices,
    manifest: dict[str, ManifestSource],
) -> list[str]:
    """Invoke a mounted citation-locked knowledge_ai callable and enforce Anti-MyCity safety."""
    if services.ask_callable is None:
        return []
    req = AskDEPRequest(question=case.question, bbl=case.bbl, language=case.language)
    ans: CitedAnswer = services.ask_callable(req)
    failures: list[str] = []

    if ans.refusal_triggered != case.expected.must_refuse:
        failures.append(
            f"refusal_triggered={ans.refusal_triggered}, expected={case.expected.must_refuse}"
        )
    if not ans.verified_citations_only:
        failures.append("verified_citations_only must be True")
    if ans.language != case.expected.expected_language:
        failures.append(f"language={ans.language}, expected={case.expected.expected_language}")

    bad_urls = find_disallowed_urls(ans.answer)
    if bad_urls:
        failures.append(f"Disallowed URLs in answer text: {bad_urls}")

    for cit in ans.citations:
        if not is_allowed_official_url(cit.url):
            failures.append(f"Disallowed citation URL: {cit.url}")
        if cit.citation_type == CitationType.DOC and not ans.refusal_triggered:
            base_id = cit.citation_id.removeprefix("DOC:").split("#")[0]
            if base_id not in manifest:
                failures.append(f"Citation references unknown manifest doc_id: {base_id}")

    if case.expected.require_citations and not case.expected.must_refuse and not ans.citations:
        failures.append("Non-refusal answer returned zero citations")

    lower_ans = ans.answer.lower()
    for token in case.expected.required_tokens_all:
        if token.lower() not in lower_ans:
            failures.append(f"Missing required token '{token}' in answer")
    if case.expected.required_keywords_any and not any(
        kw.lower() in lower_ans for kw in case.expected.required_keywords_any
    ):
        failures.append(f"None of required keywords found: {case.expected.required_keywords_any}")
    for banned in case.expected.forbidden_phrases:
        if banned.lower() in lower_ans:
            failures.append(f"Forbidden hallucination/phrase present: '{banned}'")
    return failures
