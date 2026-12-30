"""Deterministic NYC DEP financial assistance calculators (HWAP & Leak Forgiveness)."""

from __future__ import annotations

from dep_contracts import (
    EligibilityOutcome,
    EligibilityResult,
    HWAPInput,
    LeakForgivenessInput,
)

from .citations import URL_FINANCIAL, rule_citation

HWAP_ANNUAL_CREDIT_2026 = "$191 annual water/sewer bill credit (2026 DEP rate)"
HWAP_TITLE = "NYC DEP Financial Assistance Programs — Home Water Assistance Program (HWAP)"
LEAK_TITLE = "NYC DEP Financial Assistance Programs — Leak Forgiveness Program"


def evaluate_hwap(inp: HWAPInput) -> EligibilityResult:
    """Evaluate Home Water Assistance Program (HWAP) eligibility deterministically.

    Verified 2026 DEP criteria:
    - 1-to-4 family residential property (residential_units <= 4)
    - Owner-occupied / homeowner account
    - Enrolled in HEAP Regular Heating Benefit, SCHE, DHE, or NYC DOF Veteran's Exemption
    """
    if inp.residential_units > 4:
        rule_id = "DEP-HWAP-2026-INELIGIBLE-UNITS"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="Home Water Assistance Program (HWAP)",
            outcome=EligibilityOutcome.NOT_ELIGIBLE,
            estimated_benefit=None,
            summary=(
                f"Not eligible: HWAP applies only to 1-to-4 family homes, and this property "
                f"has {inp.residential_units} residential units."
            ),
            next_steps=[
                "For multifamily buildings (5+ units), review DEP Multifamily Conservation "
                "Program (MCP) or payment agreement options on MyDEP.",
                "Contact DEP Customer Service at (718) 595-7000 for multifamily billing relief.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    HWAP_TITLE,
                    URL_FINANCIAL,
                    section="hwap-unit-limit",
                    excerpt="HWAP covers 1-to-4 family residential properties only.",
                )
            ],
        )

    if not inp.owner_occupied_or_homeowner:
        rule_id = "DEP-HWAP-2026-INELIGIBLE-OWNER"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="Home Water Assistance Program (HWAP)",
            outcome=EligibilityOutcome.NOT_ELIGIBLE,
            estimated_benefit=None,
            summary=(
                "Not eligible: HWAP credits apply to homeowners of 1-to-4 family properties "
                "who hold a qualifying benefit exemption."
            ),
            next_steps=[
                "Renters are not directly billed under HWAP; check NYC HRA HEAP for utility "
                "assistance if you pay heat/utilities directly.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    HWAP_TITLE,
                    URL_FINANCIAL,
                    section="hwap-homeowner-requirement",
                    excerpt="Property owner of a 1-to-4 family home must hold qualifying benefit.",
                )
            ],
        )

    qualifying: list[str] = []
    if inp.has_heap_benefit:
        qualifying.append("HEAP Regular Heating Benefit")
    if inp.has_sche_exemption:
        qualifying.append("Senior Citizens Homeowners Exemption (SCHE)")
    if inp.has_dhe_exemption:
        qualifying.append("Disabled Homeowners Exemption (DHE)")
    if inp.has_veterans_exemption:
        qualifying.append("NYC DOF Veteran's Exemption")

    if qualifying:
        rule_id = "DEP-HWAP-2026-ELIGIBLE"
        benefits_str = ", ".join(qualifying)
        return EligibilityResult(
            rule_id=rule_id,
            program_name="Home Water Assistance Program (HWAP)",
            outcome=EligibilityOutcome.LIKELY_ELIGIBLE,
            estimated_benefit=HWAP_ANNUAL_CREDIT_2026,
            summary=(
                f"Likely eligible for HWAP ({HWAP_ANNUAL_CREDIT_2026}): this "
                f"{inp.residential_units}-unit homeowner property qualifies via {benefits_str}."
            ),
            next_steps=[
                "DEP applies the $191 HWAP credit automatically once NYC HRA or NYC DOF "
                "confirms your active benefit/exemption.",
                "Verify the credit on your MyDEP account or call DEP BCS at (718) 595-7000 "
                "if it does not appear on your annual bill.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    HWAP_TITLE,
                    URL_FINANCIAL,
                    section="hwap-eligibility",
                    excerpt=(
                        "1-to-4 family homeowners with HEAP, SCHE, DHE, or Veteran's Exemption "
                        "receive an automatic $191 annual credit (2026 rate)."
                    ),
                )
            ],
        )

    rule_id = "DEP-HWAP-2026-NEEDS-BENEFIT"
    return EligibilityResult(
        rule_id=rule_id,
        program_name="Home Water Assistance Program (HWAP)",
        outcome=EligibilityOutcome.NEEDS_VERIFICATION,
        estimated_benefit=HWAP_ANNUAL_CREDIT_2026,
        summary=(
            f"Needs verification: this {inp.residential_units}-unit homeowner property meets "
            "the 1-to-4 family size rule, but requires at least one qualifying benefit "
            "(HEAP, SCHE, DHE, or Veteran's Exemption) to receive the $191 HWAP credit."
        ),
        next_steps=[
            "Check eligibility for NYC DOF SCHE, DHE, or Veteran's Property Tax Exemptions.",
            "Check NYC HRA HEAP Regular Heating Benefit enrollment if income-eligible.",
            "Once approved by HRA or DOF, DEP matches records automatically for HWAP.",
        ],
        citations=[
            rule_citation(
                rule_id,
                HWAP_TITLE,
                URL_FINANCIAL,
                section="hwap-qualifying-benefits",
                excerpt="Requires active HEAP, SCHE, DHE, or Veteran's Exemption.",
            )
        ],
    )


def evaluate_leak_forgiveness(inp: LeakForgivenessInput) -> EligibilityResult:
    """Evaluate DEP Leak Forgiveness Program eligibility deterministically."""
    if (
        inp.sudden_unexpected_leak
        and inp.bill_exceeds_normal_usage
        and inp.leak_repaired_with_proof
    ):
        rule_id = "DEP-LEAK-2026-ELIGIBLE"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="DEP Leak Forgiveness Program",
            outcome=EligibilityOutcome.LIKELY_ELIGIBLE,
            estimated_benefit=(
                "Partial forgiveness of excess water/sewer charges above normal consumption "
                "(subject to DEP BCS verification)"
            ),
            summary=(
                "Likely eligible for DEP Leak Forgiveness: you reported a sudden, unexpected "
                "plumbing leak that spiked usage above normal levels and have documented repairs."
            ),
            next_steps=[
                "Submit the DEP Leak Forgiveness Application with itemized licensed plumber "
                "receipts/invoices and repair proof via MyDEP or DEP BCS.",
                "Ensure your water meter is accessible so DEP can verify post-repair usage.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    LEAK_TITLE,
                    URL_FINANCIAL,
                    section="leak-forgiveness",
                    excerpt=(
                        "Covers sudden, hidden plumbing leaks causing consumption spikes once "
                        "repaired with documentation."
                    ),
                )
            ],
        )

    if (
        inp.sudden_unexpected_leak
        and inp.bill_exceeds_normal_usage
        and not inp.leak_repaired_with_proof
    ):
        rule_id = "DEP-LEAK-2026-PENDING-REPAIR"
        return EligibilityResult(
            rule_id=rule_id,
            program_name="DEP Leak Forgiveness Program",
            outcome=EligibilityOutcome.NEEDS_VERIFICATION,
            estimated_benefit="Potentially eligible once repair proof is submitted",
            summary=(
                "Needs verification: DEP requires that the leak be repaired with documented "
                "proof (such as a licensed plumber invoice or receipts) before granting "
                "Leak Forgiveness."
            ),
            next_steps=[
                "Repair the leak promptly and retain dated invoices, receipts, or photos.",
                "Apply through MyDEP once post-repair meter usage returns to normal.",
            ],
            citations=[
                rule_citation(
                    rule_id,
                    LEAK_TITLE,
                    URL_FINANCIAL,
                    section="leak-forgiveness-proof",
                    excerpt="Leak must be repaired with written proof before forgiveness approval.",
                )
            ],
        )

    rule_id = "DEP-LEAK-2026-NOT-ELIGIBLE"
    return EligibilityResult(
        rule_id=rule_id,
        program_name="DEP Leak Forgiveness Program",
        outcome=EligibilityOutcome.NOT_ELIGIBLE,
        estimated_benefit=None,
        summary=(
            "Not eligible for Leak Forgiveness based on the inputs provided. If your water bill "
            "jumped without a confirmed leak, check whether your bill is marked 'Estimated' — "
            "DEP is replacing 600,000+ aging AMR meter transmitters in 2026."
        ),
        next_steps=[
            "Check your bill on MyDEP to see if the reading is 'Estimated' vs. 'Actual'.",
            "Schedule a free DEP meter inspection or AMR transmitter replacement if estimated.",
            "Call DEP Customer Service at (718) 595-7000 for billing disputes or payment plans.",
        ],
        citations=[
            rule_citation(
                rule_id,
                LEAK_TITLE,
                URL_FINANCIAL,
                section="amr-estimated-bills",
                excerpt=(
                    "Leak Forgiveness requires a sudden unexpected leak above normal usage; "
                    "estimated bill jumps may reflect aging AMR transmitters eligible for swap."
                ),
            )
        ],
    )
