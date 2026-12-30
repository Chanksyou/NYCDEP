"""Deterministic NYC DEP Lead Service Line (LSL) ownership & replacement rules."""

from __future__ import annotations

from dep_contracts import (
    Borough,
    BuildingContext,
    EligibilityOutcome,
    EligibilityResult,
    LeadServiceLineStatus,
    LeadStatus,
)

from .citations import URL_FREE_LEAD_KIT, URL_LSL_PLAN, rule_citation


def evaluate_lsl_guidance(
    lsl: LeadServiceLineStatus,
    building: BuildingContext,
    borough: Borough,
) -> EligibilityResult:
    """Deterministic NYC DEP Lead Service Line (LSL) ownership & free-replacement guidance."""
    lcri_note = (
        "Under the federal EPA LCRI, the lead action level drops from 15 µg/L to 10 µg/L "
        "on November 1, 2027, with full LSL replacement mandated by 2037."
    )
    kit_step = (
        f"Any NYC resident (renter or owner) can request a free DEP lead water test kit "
        f"via 311 or {URL_FREE_LEAD_KIT} (results mailed in ~30 days)."
    )

    if lsl.status == LeadStatus.NOT_LEAD:
        rule_id = "DEP-LSL-2026-NOT-LEAD"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="NYC DEP Lead Service Line (LSL) Replacement Program",
            outcome=EligibilityOutcome.NOT_ELIGIBLE,
            estimated_benefit="Free DEP lead water test kit available to all residents",
            summary=(
                f"DEP records indicate this {borough.value} parcel has a Non-Lead service line "
                f"({lsl.raw_material or 'Non-Lead'}), so it does not require LSL replacement. "
                "NYC water mains are lead-free, though pre-1986 household plumbing/solder can "
                "still release lead."
            ),
            next_steps=[
                kit_step,
                "Run cold tap water for 30+ seconds before drinking if pipes sat unused.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC Lead Service Line Replacement Plan (2025) & Free Test Kits",
                    URL_LSL_PLAN,
                    section="non-lead-guidance",
                    excerpt="NYC mains are lead-free; any resident may order a free lead test kit.",
                )
            ],
        )

    lead_likely = lsl.status in (
        LeadStatus.LEAD,
        LeadStatus.POTENTIAL_LEAD,
        LeadStatus.GALVANIZED_REQUIRING_REPLACEMENT,
    )

    if lead_likely and lsl.in_active_free_replacement_zone:
        rule_id = "DEP-LSL-2026-ACTIVE-ZONE"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="NYC DEP Free Lead Service Line Replacement Program",
            outcome=EligibilityOutcome.NEEDS_VERIFICATION,
            estimated_benefit=(
                "Free private LSL replacement if parcel receives official DEP outreach "
                "postcard/flyer or is impacted by DDC/DEP street work"
            ),
            summary=(
                f"Parcel is in an active/expanding DEP free LSL outreach area ({borough.value}) "
                f"with service line status '{lsl.status.value}'. Private owners normally own "
                "the service line; outside DDC/DEP street digs, free replacement requires "
                f"receiving an official DEP postcard/flyer for your block. {lcri_note}"
            ),
            next_steps=[
                "Watch for and respond to an official DEP postcard/flyer confirming free "
                "replacement enrollment for your property.",
                kit_step,
                "Check NYC DEP LSL map or 311 to confirm whether DDC/DEP street work affects "
                "your block.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC Lead Service Line Replacement Plan (2025) — Active Zone Postcard Rule",
                    URL_LSL_PLAN,
                    section="free-replacement-active-zone",
                    excerpt=(
                        "Free replacement expands neighborhood-by-neighborhood (Bronx CB12, "
                        "Flushing, Borough Park) and requires an official DEP postcard/flyer "
                        "outside DDC street digs."
                    ),
                )
            ],
        )

    if lead_likely:
        rule_id = "DEP-LSL-2026-NON-ZONE"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="NYC DEP Free Lead Service Line Replacement Program",
            outcome=EligibilityOutcome.NOT_ELIGIBLE,
            estimated_benefit="Free DEP lead water test kit only (unless impacted by DDC/DEP dig)",
            summary=(
                f"Not automatically eligible for citywide free replacement: in NYC, private "
                f"property owners own the water service line. This {borough.value} parcel is "
                "outside an active DEP postcard outreach zone, so DEP does not automatically "
                "pay for private replacement unless DDC/DEP street work disturbs the line. "
                f"{lcri_note}"
            ),
            next_steps=[
                kit_step,
                "Ask a licensed master plumber for replacement options or check whether upcoming "
                "DDC/DEP water main/sewer work impacts your street.",
                "Use an NSF/ANSI 53 certified lead filter if testing detects elevated lead.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC Lead Service Line Replacement Plan (2025) — Private Ownership Rule",
                    URL_LSL_PLAN,
                    section="private-ownership-non-zone",
                    excerpt=(
                        "Private owners own the service line; DEP does not automatically pay for "
                        "replacement citywide outside active outreach zones or DDC digs."
                    ),
                )
            ],
        )

    pre_1961 = building.pre_1961_lead_era is True
    rule_id = "DEP-LSL-2026-UNKNOWN-PRE1961" if pre_1961 else "DEP-LSL-2026-UNKNOWN"
    era_note = (
        f"Because this building was built in {building.year_built} (before NYC banned new lead "
        "service lines in 1961), a lead line is possible and should be inspected."
        if pre_1961 and building.year_built
        else (
            "NYC banned new lead service lines in 1961, but DEP records for this parcel are "
            "currently unknown."
        )
    )
    return EligibilityResult(
        rule_id=rule_id,
        program_name="NYC DEP Lead Service Line (LSL) Verification & Guidance",
        outcome=EligibilityOutcome.NEEDS_VERIFICATION,
        estimated_benefit="Free DEP lead water test kit available to all residents",
        summary=(
            f"Service line material is currently Unknown in DEP records. {era_note} "
            "Free replacement applies only if lead is confirmed AND the parcel is in an active "
            f"DEP postcard outreach zone or impacted by DDC/DEP street work. {lcri_note}"
        ),
        next_steps=[
            kit_step,
            "Have a licensed plumber or building superintendent inspect where the water line "
            "enters the basement and report verified material to DEP.",
        ],
        citations=[
            rule_citation(
                rule_id,
                "NYC Lead Service Line Replacement Plan (2025) — Unknown Material & 1961 Ban",
                URL_LSL_PLAN,
                section="unknown-lsl-pre1961",
                excerpt="NYC banned new LSLs in 1961; unknown lines require verification.",
            )
        ],
    )
