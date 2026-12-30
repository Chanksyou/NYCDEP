"""Deterministic NYC DEP 311 and enforcement routing rules."""

from __future__ import annotations

from dep_contracts import Triage311Input, Triage311Result

from .citations import (
    URL_311,
    URL_311_NOISE,
    URL_ASBESTOS,
    URL_IDLING,
    URL_NOISE,
    rule_citation,
)

_EMERGENCY_TOKENS = (
    "water main break",
    "main break",
    "gushing",
    "burst main",
    "sewer backup",
    "raw sewage",
    "sewage in basement",
    "flooded street",
    "street flooding",
    "active flooding",
)
_RESIDENTIAL_NOISE_TOKENS = (
    "neighbor",
    "neighbour",
    "upstairs",
    "downstairs",
    "loud music",
    "party",
    "barking dog",
    "roommate",
    "apartment noise",
    "residential noise",
    "stereo",
    "loud tv",
)
_IDLING_TOKENS = ("idling", "idle", "truck engine", "bus engine", "commercial vehicle exhaust")
_DEP_NOISE_TOKENS = (
    "construction noise",
    "jackhammer",
    "commercial noise",
    "after-hours construction",
    "after hours construction",
    "hvac",
    "air conditioner",
    "exhaust fan",
    "generator",
    "compressor",
    "noise",
)
_BWSO_TOKENS = (
    "catch basin",
    "storm drain",
    "clogged",
    "hydrant",
    "water quality",
    "brown water",
    "discolored water",
    "lead",
    "sewer",
    "drain",
    "water leak",
    "no water",
    "low water pressure",
    "water pressure",
    "manhole",
    "odor",
)
_BEC_TOKENS = ("asbestos", "dust", "smoke", "fumes", "air quality", "backflow", "industrial waste")


def triage_311(inp: Triage311Input) -> Triage311Result:
    """Route a resident environmental/water/noise report to the exact responsible agency."""
    text = inp.issue_category.strip().lower()

    if inp.is_emergency_flood_or_main_break or any(tok in text for tok in _EMERGENCY_TOKENS):
        rule_id = "DEP-311-EMERGENCY-BWSO"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="NYC Department of Environmental Protection (DEP)",
            dep_bureau="Bureau of Water and Sewer Operations (BWSO)",
            channel_name="311 Emergency Dispatch (Call 311 immediately; 911 if life-safety risk)",
            urgency="EMERGENCY",
            action_url=URL_311,
            summary=(
                "Urgent DEP water/sewer incident: call 311 immediately for DEP BWSO emergency "
                "dispatch (or 911 if there is an electrical or life-safety hazard)."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC 311 / DEP BWSO Water & Sewer Emergency Dispatch",
                    URL_311,
                    section="bwso-emergency",
                    excerpt=(
                        "Water main breaks, street flooding, and sewer backups route to DEP BWSO."
                    ),
                )
            ],
        )

    if any(tok in text for tok in _RESIDENTIAL_NOISE_TOKENS):
        rule_id = "DEP-311-ROUTING-NYPD-NOISE"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="New York City Police Department (NYPD) — NOT NYC DEP",
            dep_bureau=None,
            channel_name="311 (NYPD Residential Noise Complaint)",
            urgency="NON-EMERGENCY",
            action_url=URL_311_NOISE,
            summary=(
                "Residential neighbor noise (music, parties, footsteps, barking dogs) is handled "
                "by NYPD via 311—not NYC DEP. DEP enforces construction, commercial, and "
                "mechanical/HVAC noise under the NYC Noise Code."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC 311 Noise Jurisdiction (NYPD vs. DEP)",
                    URL_311_NOISE,
                    section="residential-noise-nypd",
                    excerpt="Residential neighbor noise is enforced by NYPD, not DEP.",
                )
            ],
        )

    if any(tok in text for tok in _IDLING_TOKENS):
        rule_id = "DEP-311-CITIZENS-AIR-IDLING"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="NYC Department of Environmental Protection (DEP)",
            dep_bureau="Bureau of Environmental Compliance (BEC)",
            channel_name="DEP Citizens Air Complaint Program",
            urgency="STANDARD",
            action_url=URL_IDLING,
            summary=(
                "Commercial trucks and buses idling > 3 minutes (or > 1 minute adjacent to a "
                "school) can be reported with time-stamped video via the DEP Citizens Air "
                "Complaint Program (passenger cars are not eligible for CACP)."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Citizens Air Complaint Program & Anti-Idling Law",
                    URL_IDLING,
                    section="idling-limits",
                    excerpt="Commercial idling > 3 min (> 1 min near schools) enforced by DEP BEC.",
                )
            ],
        )

    if any(tok in text for tok in _DEP_NOISE_TOKENS):
        rule_id = "DEP-311-BEC-NOISE"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="NYC Department of Environmental Protection (DEP)",
            dep_bureau="Bureau of Environmental Compliance (BEC)",
            channel_name="311 (DEP Construction & Commercial Noise Enforcement)",
            urgency="STANDARD",
            action_url=URL_NOISE,
            summary=(
                "Construction, commercial, and mechanical/HVAC noise is enforced by DEP BEC "
                "under the NYC Noise Code (updated June 2026). Construction sites must post a "
                "Noise Mitigation Plan (NMP) and hold an ANMP/variance for after-hours work."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Construction Noise Mitigation Rules (2026 Update)",
                    URL_NOISE,
                    section="construction-noise",
                    excerpt=(
                        "DEP BEC enforces construction/commercial noise and NMP/ANMP compliance."
                    ),
                )
            ],
        )

    if any(tok in text for tok in _BWSO_TOKENS):
        rule_id = "DEP-311-BWSO-SERVICE"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="NYC Department of Environmental Protection (DEP)",
            dep_bureau="Bureau of Water and Sewer Operations (BWSO)",
            channel_name="311 (NYC DEP Water & Sewer Service Request)",
            urgency="STANDARD",
            action_url=URL_311,
            summary=(
                "Clogged catch basins, leaking hydrants, water quality issues, lead test kit "
                "requests, and sewer complaints route to DEP BWSO through 311."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC 311 / DEP BWSO Service Requests",
                    URL_311,
                    section="bwso-service",
                    excerpt="Catch basins, hydrants, water quality, and sewers route to DEP BWSO.",
                )
            ],
        )

    if any(tok in text for tok in _BEC_TOKENS):
        rule_id = "DEP-311-BEC-COMPLIANCE"
        return Triage311Result(
            rule_id=rule_id,
            responsible_agency="NYC Department of Environmental Protection (DEP)",
            dep_bureau="Bureau of Environmental Compliance (BEC)",
            channel_name="311 (NYC DEP Environmental Compliance)",
            urgency="STANDARD",
            action_url=URL_ASBESTOS,
            summary=(
                "Asbestos disturbance, industrial air emissions, dust/fumes, and backflow "
                "concerns route to NYC DEP BEC via 311."
            ),
            citations=[
                rule_citation(
                    rule_id,
                    "NYC DEP Bureau of Environmental Compliance (BEC)",
                    URL_ASBESTOS,
                    section="bec-enforcement",
                    excerpt="DEP BEC handles asbestos, air quality, and compliance enforcement.",
                )
            ],
        )

    rule_id = "DEP-311-GENERAL"
    return Triage311Result(
        rule_id=rule_id,
        responsible_agency="NYC 311 (Verify DEP vs. Partner Agency Jurisdiction)",
        dep_bureau=None,
        channel_name="NYC 311 Portal",
        urgency="STANDARD",
        action_url=URL_311,
        summary=(
            "Submit this issue through NYC 311 so it is routed to the right city agency "
            "(DEP handles water supply, sewers, catch basins, construction/commercial noise, "
            "asbestos, and commercial air idling)."
        ),
        citations=[
            rule_citation(
                rule_id,
                "NYC 311 Service Request Routing",
                URL_311,
                section="general-routing",
                excerpt="NYC 311 routes resident reports to DEP or partner agencies.",
            )
        ],
    )
