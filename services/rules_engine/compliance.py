"""Deterministic NYC DEP compliance calculators (Asbestos ACP-5/ACP-7 & USWR)."""

from __future__ import annotations

from dep_contracts import AsbestosInput, ComplianceDecision, USWRInput

from .citations import URL_ASBESTOS, URL_USWR, rule_citation

ASBESTOS_MAX_ACP5_LF = 25.0
ASBESTOS_MAX_ACP5_SF = 10.0

USWR_SOIL_SQFT_TRIGGER = 20_000.0
USWR_IMPERVIOUS_SQFT_TRIGGER = 5_000.0


def evaluate_asbestos(inp: AsbestosInput) -> ComplianceDecision:
    """Determine ACP-5 vs. ACP-7 asbestos filing under 15 RCNY Chapter 1 (§ 1-22 / § 1-23)."""
    thresholds = {
        "acp5_max_linear_feet": f"<= {ASBESTOS_MAX_ACP5_LF} linear feet",
        "acp5_max_square_feet": f"<= {ASBESTOS_MAX_ACP5_SF} square feet",
        "acp7_trigger": (
            f"> {ASBESTOS_MAX_ACP5_LF} linear feet OR > {ASBESTOS_MAX_ACP5_SF} square feet of ACM"
        ),
        "submitted_linear_feet": f"{inp.disturbed_linear_feet} LF",
        "submitted_square_feet": f"{inp.disturbed_square_feet} SF",
        "built_before_1987": str(inp.building_built_before_1987),
    }

    exceeds_minor = (
        inp.disturbed_linear_feet > ASBESTOS_MAX_ACP5_LF
        or inp.disturbed_square_feet > ASBESTOS_MAX_ACP5_SF
    )

    if inp.will_disturb_acm and exceeds_minor:
        rule_id = "DEP-ASBESTOS-ACP7-REQUIRED"
        return ComplianceDecision(
            rule_id=rule_id,
            regulation_name="NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
            required_filing="ACP-7 (Asbestos Project Notification in ARTS)",
            summary=(
                f"ACP-7 required: disturbing {inp.disturbed_linear_feet} linear feet and "
                f"{inp.disturbed_square_feet} square feet of ACM exceeds the ACP-5 minor-project "
                f"limit (> {ASBESTOS_MAX_ACP5_LF} LF or > {ASBESTOS_MAX_ACP5_SF} SF). "
                "File ACP-7 in ARTS at least 7 calendar days before work begins."
            ),
            thresholds_applied=thresholds,
            next_steps=[
                "Retain a NYC DEP-certified asbestos investigator (owner's responsibility) "
                "to complete the required survey.",
                "Hire a DEP-licensed asbestos abatement contractor to file ACP-7 in ARTS with "
                "applicable fee at least 7 days ahead of work.",
                "Obtain ACP-21 / project completion clearance before DOB sign-off.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Asbestos Control Program Rules (15 RCNY Chapter 1 — ACP-5 & ACP-7)",
                    URL_ASBESTOS,
                    section="acp-7-thresholds",
                    excerpt=(
                        "ACP-7 required when disturbing > 25 linear feet or > 10 square feet of "
                        "ACM; file in ARTS at least 7 days ahead."
                    ),
                )
            ],
        )

    if inp.exempt_activity:
        rule_id = "DEP-ASBESTOS-ACP5-EXEMPT"
        return ComplianceDecision(
            rule_id=rule_id,
            regulation_name="NYC DEP Asbestos Control Program (15 RCNY § 1-23)",
            required_filing="ACP-5 / Exempt Activity Verification (15 RCNY § 1-23)",
            summary=(
                "ACP-5 / Exempt Activity: the work qualifies as an exempt activity under "
                "15 RCNY § 1-23 and does not exceed ACP-7 asbestos disturbance thresholds."
            ),
            thresholds_applied=thresholds,
            next_steps=[
                "Confirm the exact scope qualifies as exempt under 15 RCNY § 1-23 with your "
                "architect/engineer and DEP-certified investigator if DOB filing is required.",
                "Stop work immediately if suspect ACM is unexpectedly encountered.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Asbestos Control Program Rules (15 RCNY Chapter 1 — ACP-5 & ACP-7)",
                    URL_ASBESTOS,
                    section="acp-5-exempt",
                    excerpt="Exempt activities under 15 RCNY § 1-23 do not require ACP-7 filing.",
                )
            ],
        )

    if not inp.will_disturb_acm:
        rule_id = (
            "DEP-ASBESTOS-ACP5-POST1987"
            if not inp.building_built_before_1987
            else "DEP-ASBESTOS-ACP5-NO-DISTURBANCE"
        )
        post_note = (
            " Building was constructed in 1987 or later; verify DOB post-1987 asbestos exemption "
            "documentation."
            if not inp.building_built_before_1987
            else " A DEP-certified asbestos investigator must still complete the survey and sign "
            "Form ACP-5 (owner's responsibility, not the contractor's)."
        )
        return ComplianceDecision(
            rule_id=rule_id,
            regulation_name="NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
            required_filing="ACP-5 (Not an Asbestos Project)",
            summary=(
                "ACP-5 applicable: no asbestos-containing material (ACM) will be disturbed."
                + post_note
            ),
            thresholds_applied=thresholds,
            next_steps=[
                "Have a DEP-certified asbestos investigator inspect the work area and file "
                "Form ACP-5 in ARTS if required for your DOB permit.",
                "Never rely on a general contractor to waive the asbestos survey requirement.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Asbestos Control Program Rules (15 RCNY Chapter 1 — ACP-5 & ACP-7)",
                    URL_ASBESTOS,
                    section="acp-5-no-disturbance",
                    excerpt="ACP-5 applies when no ACM is present or ACM remains undisturbed.",
                )
            ],
        )

    rule_id = "DEP-ASBESTOS-ACP5-MINOR"
    return ComplianceDecision(
        rule_id=rule_id,
        regulation_name="NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
        required_filing="ACP-5 (Minor Asbestos Project — <= 25 LF and <= 10 SF)",
        summary=(
            f"ACP-5 (Minor Project) applicable: disturbing {inp.disturbed_linear_feet} linear feet "
            f"and {inp.disturbed_square_feet} square feet of ACM stays at or below both minor "
            f"limits (<= {ASBESTOS_MAX_ACP5_LF} LF and <= {ASBESTOS_MAX_ACP5_SF} SF)."
        ),
        thresholds_applied=thresholds,
        next_steps=[
            "Have a DEP-certified asbestos investigator confirm quantities and file Form ACP-5 "
            "in ARTS (property owner's responsibility).",
            "Follow NYC DEP minor-project work practices; if scope increases above 25 LF or "
            "10 SF, an ACP-7 filing is required.",
        ],
        citations=[
            rule_citation(
                rule_id,
                "NYC DEP Asbestos Control Program Rules (15 RCNY Chapter 1 — ACP-5 & ACP-7)",
                URL_ASBESTOS,
                section="acp-5-minor-project",
                excerpt=(
                    "Minor projects disturbing <= 25 linear feet AND <= 10 square feet of ACM "
                    "qualify for ACP-5."
                ),
            )
        ],
    )


def evaluate_uswr(inp: USWRInput) -> ComplianceDecision:
    """Evaluate NYC Unified Stormwater Rule (USWR) permit & SWPPP thresholds."""
    triggered_soil = inp.soil_disturbance_sqft >= USWR_SOIL_SQFT_TRIGGER
    triggered_imp = inp.new_impervious_sqft >= USWR_IMPERVIOUS_SQFT_TRIGGER
    thresholds = {
        "soil_disturbance_threshold": ">= 20,000 sq ft",
        "new_impervious_threshold": ">= 5,000 sq ft",
        "submitted_soil_disturbance_sqft": f"{inp.soil_disturbance_sqft:,.1f} sq ft",
        "submitted_new_impervious_sqft": f"{inp.new_impervious_sqft:,.1f} sq ft",
    }

    if triggered_soil or triggered_imp:
        rule_id = "DEP-USWR-PERMIT-REQUIRED"
        reasons: list[str] = []
        if triggered_soil:
            reasons.append(f"soil disturbance ({inp.soil_disturbance_sqft:,.1f} sq ft >= 20,000)")
        if triggered_imp:
            reasons.append(
                f"new impervious surface ({inp.new_impervious_sqft:,.1f} sq ft >= 5,000)"
            )
        return ComplianceDecision(
            rule_id=rule_id,
            regulation_name="NYC Unified Stormwater Rule (USWR)",
            required_filing="DEP Stormwater Construction Permit & SWPPP",
            summary=(
                "USWR Stormwater Construction Permit & SWPPP required: project triggers "
                + " and ".join(reasons)
                + "."
            ),
            thresholds_applied=thresholds,
            next_steps=[
                "Prepare a Stormwater Pollution Prevention Plan (SWPPP) meeting the NYC "
                "Stormwater Manual.",
                "Submit a Stormwater Construction Permit application to DEP BEPA before "
                "commencing site disturbance.",
                "Coordinate Site Connection Proposal (SCP) / House Connection Proposal with DEP "
                "BWSO as required.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    "NYC Unified Stormwater Rule (USWR) & NYC Stormwater Manual",
                    URL_USWR,
                    section="uswr-thresholds",
                    excerpt=(
                        "USWR triggers at >= 20,000 sq ft of soil disturbance OR >= 5,000 sq ft "
                        "of new impervious surface."
                    ),
                )
            ],
        )

    rule_id = "DEP-USWR-BELOW-THRESHOLD"
    return ComplianceDecision(
        rule_id=rule_id,
        regulation_name="NYC Unified Stormwater Rule (USWR)",
        required_filing="No USWR Stormwater Construction Permit Required",
        summary=(
            f"Below USWR thresholds: {inp.soil_disturbance_sqft:,.1f} sq ft soil disturbance "
            f"(< 20,000 sq ft) and {inp.new_impervious_sqft:,.1f} sq ft new impervious area "
            "(< 5,000 sq ft) do not trigger a DEP Stormwater Construction Permit."
        ),
        thresholds_applied=thresholds,
        next_steps=[
            "Verify whether a standard DEP Site Connection Proposal (SCP) or DOB drainage "
            "filing still applies for sewer connections.",
            "Re-evaluate under USWR if phased construction cumulatively reaches >= 20,000 sq ft "
            "soil disturbance or >= 5,000 sq ft new impervious area.",
        ],
        citations=[
            rule_citation(
                rule_id,
                "NYC Unified Stormwater Rule (USWR) & NYC Stormwater Manual",
                URL_USWR,
                section="uswr-thresholds",
                excerpt="Projects below both 20,000 sq ft soil and 5,000 sq ft impervious limits.",
            )
        ],
    )
