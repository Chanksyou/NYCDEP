"""Verified official NYC DEP citations for deterministic rules_engine outputs."""

from __future__ import annotations

from dep_contracts import Citation, CitationType

VERIFIED_DATE = "2026-12-30"

URL_FINANCIAL = "https://www.nyc.gov/site/dep/pay-my-bills/financial-assistance-programs.page"
URL_LSL_PLAN = (
    "https://www.nyc.gov/assets/dep/downloads/pdf/water/water-monitoring/"
    "monitoring-for-lead/lead-service-line-replacement-plan.pdf"
)
URL_FREE_LEAD_KIT = "https://www.nyc.gov/site/dep/water/lead-in-household-plumbing.page"
URL_ASBESTOS = "https://www.nyc.gov/site/dep/environment/asbestos-abatement.page"
URL_USWR = "https://www.nyc.gov/site/dep/water/unified-stormwater-rule.page"
URL_NOISE = "https://www.nyc.gov/site/dep/environment/noise-code.page"
URL_IDLING = "https://www.nyc.gov/site/dep/environment/idling-citizens-air-complaint-program.page"
URL_CLOUDBURST = "https://www.nyc.gov/site/dep/environment/cloudburst.page"
URL_311 = "https://portal.311.nyc.gov/"
URL_311_NOISE = "https://portal.311.nyc.gov/article/?kanumber=KA-01017"


def rule_citation(
    rule_id: str,
    title: str,
    url: str,
    section: str | None = None,
    excerpt: str | None = None,
) -> Citation:
    """Create a deterministic RULE citation backed by an official nyc.gov source."""
    return Citation(
        citation_id=f"RULE:{rule_id}",
        citation_type=CitationType.RULE,
        title=title,
        url=url,
        section=section,
        verified_date=VERIFIED_DATE,
        excerpt=excerpt,
    )
