"""Deterministic rule-first intent router invoking services/rules_engine."""

from __future__ import annotations

import re

from dep_contracts import (
    AddressDossier,
    AsbestosInput,
    Borough,
    BuildingContext,
    ComplianceDecision,
    EligibilityResult,
    HWAPInput,
    LeadServiceLineStatus,
    LeadStatus,
    LeakForgivenessInput,
    Triage311Input,
    Triage311Result,
    USWRInput,
)

from services.rules_engine import (
    evaluate_asbestos,
    evaluate_hwap,
    evaluate_leak_forgiveness,
    evaluate_lsl_guidance,
    evaluate_uswr,
    triage_311,
)

RuleOutput = EligibilityResult | ComplianceDecision | Triage311Result

_UNITS_RE = re.compile(r"(\d+)\s*[-\s]*(?:family|unit|units|dwelling|apartments?)\b", re.I)
_LF_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:linear\s*feet|linear\s*ft|lf)\b", re.I)
_SF_RE = re.compile(r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:square\s*feet|sq\.?\s*ft\.?|sqft|sf)\b", re.I)
_SOIL_RE = re.compile(
    r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:sq\.?\s*ft\.?|sqft|square\s*feet)\s*(?:of\s*)?"
    r"(?:soil|disturbance|excavation)",
    re.I,
)
_IMP_RE = re.compile(
    r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:sq\.?\s*ft\.?|sqft|square\s*feet)\s*(?:of\s*)?"
    r"(?:new\s*)?impervious",
    re.I,
)


def _to_float(num_str: str) -> float:
    return float(num_str.replace(",", ""))


def _infer_borough(q: str, dossier: AddressDossier | None) -> Borough:
    if dossier is not None:
        return dossier.address.borough
    if "bronx" in q:
        return Borough.BRONX
    if "brooklyn" in q:
        return Borough.BROOKLYN
    if "queens" in q:
        return Borough.QUEENS
    if "staten island" in q:
        return Borough.STATEN_ISLAND
    return Borough.MANHATTAN


def route_deterministic_rules(
    question: str, dossier: AddressDossier | None = None
) -> list[RuleOutput]:
    """Invoke deterministic services/rules_engine calculators BEFORE any LLM synthesis."""
    q = question.lower()
    results: list[RuleOutput] = []

    if any(
        tok in q
        for tok in ("hwap", "home water assistance", "water bill credit", "sche", "dhe", "heap")
    ):
        unit_match = _UNITS_RE.search(q)
        units = (
            int(unit_match.group(1))
            if unit_match
            else (
                dossier.building.units_residential
                if dossier and dossier.building.units_residential
                else 1
            )
        )
        is_renter = any(tok in q for tok in ("renter", "tenant", "renting"))
        results.append(
            evaluate_hwap(
                HWAPInput(
                    residential_units=max(1, units),
                    owner_occupied_or_homeowner=not is_renter,
                    has_heap_benefit="heap" in q,
                    has_sche_exemption="sche" in q or "senior" in q,
                    has_dhe_exemption="dhe" in q or "disabled" in q,
                    has_veterans_exemption="veteran" in q,
                )
            )
        )

    if any(
        tok in q
        for tok in ("leak forgiveness", "hidden leak", "water bill spike", "sudden leak", "amr")
    ):
        repaired = any(
            tok in q for tok in ("repaired", "fixed", "plumber receipt", "plumber proof")
        )
        sudden = "leak" in q and "estimated" not in q
        results.append(
            evaluate_leak_forgiveness(
                LeakForgivenessInput(
                    sudden_unexpected_leak=sudden,
                    leak_repaired_with_proof=repaired,
                    bill_exceeds_normal_usage=True,
                )
            )
        )

    if any(tok in q for tok in ("asbestos", "acp-5", "acp-7", "acp5", "acp7", "acm")):
        lf_match = _LF_RE.search(q)
        sf_match = _SF_RE.search(q)
        lf = _to_float(lf_match.group(1)) if lf_match else 0.0
        sf = _to_float(sf_match.group(1)) if sf_match else 0.0
        no_disturb = any(
            tok in q for tok in ("no asbestos", "no acm", "not disturb", "undisturbed")
        )
        will_disturb = (lf > 0 or sf > 0 or "disturb" in q) and not no_disturb
        post_1987 = any(
            tok in q for tok in ("after 1987", "post-1987", "built in 199", "built in 20")
        )
        results.append(
            evaluate_asbestos(
                AsbestosInput(
                    building_built_before_1987=not post_1987,
                    will_disturb_acm=will_disturb,
                    disturbed_linear_feet=lf,
                    disturbed_square_feet=sf,
                    exempt_activity="exempt" in q,
                )
            )
        )

    if any(tok in q for tok in ("uswr", "stormwater", "swppp", "soil disturbance", "impervious")):
        soil_m = _SOIL_RE.search(q)
        imp_m = _IMP_RE.search(q)
        soil = _to_float(soil_m.group(1)) if soil_m else 0.0
        imp = _to_float(imp_m.group(1)) if imp_m else 0.0
        if soil == 0.0 and imp == 0.0:
            generic_sf = _SF_RE.search(q)
            if generic_sf:
                if "impervious" in q:
                    imp = _to_float(generic_sf.group(1))
                else:
                    soil = _to_float(generic_sf.group(1))
        results.append(
            evaluate_uswr(USWRInput(soil_disturbance_sqft=soil, new_impervious_sqft=imp))
        )

    if any(tok in q for tok in ("lead", "lsl", "service line", "postcard", "test kit")):
        if dossier is not None:
            results.append(
                evaluate_lsl_guidance(
                    dossier.lead_service_line, dossier.building, dossier.address.borough
                )
            )
        else:
            boro = _infer_borough(q, None)
            in_zone = any(tok in q for tok in ("cb12", "bronx", "flushing", "borough park"))
            is_condo_non_zone = any(tok in q for tok in ("condo", "upper east", "soho", "midtown"))
            has_lead_cue = "replace" in q or "lead pipe" in q or "lead line" in q
            status = LeadStatus.LEAD if has_lead_cue else LeadStatus.UNKNOWN
            pre_1961 = "pre-1961" in q or "193" in q or "192" in q
            results.append(
                evaluate_lsl_guidance(
                    LeadServiceLineStatus(
                        status=status,
                        in_active_free_replacement_zone=in_zone and not is_condo_non_zone,
                    ),
                    BuildingContext(pre_1961_lead_era=pre_1961),
                    boro,
                )
            )

    if any(
        tok in q
        for tok in (
            "311",
            "report",
            "idling",
            "catch basin",
            "water main break",
            "sewer backup",
            "street flooding",
            "construction noise",
            "jackhammer",
            "hydrant",
        )
    ):
        results.append(
            triage_311(
                Triage311Input(
                    issue_category=question,
                    borough=dossier.address.borough if dossier else None,
                    is_emergency_flood_or_main_break=any(
                        tok in q for tok in ("water main break", "raw sewage", "sewer backup")
                    ),
                )
            )
        )

    return results
