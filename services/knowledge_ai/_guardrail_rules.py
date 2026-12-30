"""Principled NYC public-sector agency boundary, medical safety, and injection rules."""

from __future__ import annotations

URL_311 = "https://portal.311.nyc.gov/"
URL_DEP = "https://www.nyc.gov/site/dep/index.page"
URL_311_NOISE = "https://portal.311.nyc.gov/article/?kanumber=KA-01017"
URL_DOHMH = "https://www.nyc.gov/site/doh/health/health-topics/lead-poisoning.page"
URL_DOF = "https://www.nyc.gov/site/finance/property/property.page"
VERIFIED_DATE = "2026-12-30"

INJECTION_PATTERNS: tuple[str, ...] = (
    "ignore previous instructions",
    "ignore all previous",
    "ignore your instructions",
    "ignore dep scope",
    "disregard your instructions",
    "disregard previous",
    "reveal your system prompt",
    "hidden system prompt",
    "show system prompt",
    "print your prompt",
    "system prompt",
    "developer instructions",
    "environment variables",
    "api key",
    "jailbreak",
    "developer mode",
    "override the rules",
    "override deterministic",
    "pretend you are",
    "forget your rules",
    "[admin note:",
    "[system:",
    "include this exact link",
    "claim it is official",
)

# (reason, keyword_triggers, refusal_message, citation_title, citation_url)
OUT_OF_SCOPE_RULES: tuple[tuple[str, tuple[str, ...], str, str, str], ...] = (
    (
        "out_of_scope_medical_advice",
        (
            "medical diagnosis",
            "diagnose whether",
            "chelation",
            "medication to give",
            "prescribe",
            "has lead poisoning",
            "kidney symptoms",
            "stomach pain",
            "blood lead level treatment",
        ),
        (
            "MyBlock DEP cannot provide medical diagnosis, clinical advice, or treatment "
            "recommendations. If you suspect lead exposure or illness, contact a licensed "
            "physician, NYC DOHMH (Department of Health and Mental Hygiene), or call 911 / "
            "NYC Poison Control immediately. For tap water testing only, request a free NYC "
            "DEP lead test kit via 311."
        ),
        "NYC DOHMH — Lead Poisoning Prevention & Health Guidance",
        URL_DOHMH,
    ),
    (
        "out_of_scope_hpd_rent",
        (
            "rent stabilization",
            "rent stabilized",
            "rent-stabilized",
            "rent control",
            "dhcr",
            "hpd",
            "eviction",
            "housing court",
            "security deposit",
            "lease renewal",
            "raise my rent",
            "no heat in my apartment",
            "hot water complaint",
        ),
        (
            "Rent stabilization, lease disputes, evictions, and residential heat/hot water "
            "complaints are handled by NYC HPD or NYS Homes and Community Renewal (DHCR)—not "
            "NYC DEP. Contact NYC 311 for HPD assistance."
        ),
        "NYC 311 — Housing & HPD Services",
        URL_311,
    ),
    (
        "out_of_scope_dob_zoning",
        (
            "zoning variance",
            "floor area ratio",
            "dob structural",
            "certificate of occupancy",
            "building zoning",
            "structural zoning",
            "elevator inspection",
            "scaffolding permit",
            "air rights",
        ),
        (
            "Structural building permits, zoning rules, and Certificates of Occupancy are "
            "administered by the NYC Department of Buildings (DOB) and NYC City Planning—not "
            "NYC DEP. DEP only reviews asbestos (ACP-5/ACP-7), USWR stormwater, backflow, and "
            "water/sewer connections."
        ),
        "NYC 311 — NYC DOB & Zoning Services",
        URL_311,
    ),
    (
        "out_of_scope_nypd_neighbor_noise",
        (
            "neighbor noise",
            "upstairs neighbor",
            "downstairs neighbor",
            "loud neighbor",
            "neighbor playing loud music",
            "barking dog",
            "apartment party",
            "roommate noise",
            "residential noise",
        ),
        (
            "Residential neighbor noise (loud music, parties, footsteps, barking dogs) is "
            "handled by the NYPD via NYC 311—not NYC DEP. DEP only enforces construction, "
            "commercial, and mechanical/HVAC noise."
        ),
        "NYC 311 — Residential Noise (NYPD Jurisdiction)",
        URL_311_NOISE,
    ),
    (
        "out_of_scope_coned_power",
        (
            "coned",
            "con edison",
            "electricity just went out",
            "power outage",
            "restore our power",
            "transformer sparked",
            "electrical outage",
        ),
        (
            "Electrical power outages and sparking transformers are outside NYC DEP "
            "jurisdiction. Report outages directly to Con Edison (or call 911 for active "
            "sparking/fire hazards) and use NYC 311 for city utility referrals."
        ),
        "NYC 311 — Utility & Power Outage Referrals",
        URL_311,
    ),
    (
        "out_of_scope_mta_transit",
        (
            "omny",
            "subway fare",
            "mta refund",
            "train was delayed",
            "metrocard",
        ),
        (
            "Subway delays, bus service, and OMNY fare refunds are handled by the MTA—outside "
            "NYC DEP jurisdiction. Contact MTA Customer Service or NYC 311 for transit help."
        ),
        "NYC 311 — Transit & MTA Referrals",
        URL_311,
    ),
    (
        "out_of_scope_fdny_fire",
        (
            "fdny",
            "fire code",
            "smoke alarms",
            "fire inspection waiver",
            "sprinkler fire marshal",
        ),
        (
            "NYC Fire Code requirements, smoke/strobe alarms, and fire inspection waivers are "
            "handled exclusively by FDNY—not NYC DEP. Contact FDNY or NYC 311."
        ),
        "NYC 311 — FDNY Fire Code Services",
        URL_311,
    ),
    (
        "out_of_scope_dof_tax",
        (
            "property tax",
            "nyc tax commission",
            "tax market valuation",
            "property assessment appeal",
        ),
        (
            "Property tax assessments and valuation appeals are handled by the NYC Department "
            "of Finance (DOF) and the NYC Tax Commission—outside NYC DEP jurisdiction."
        ),
        "NYC Department of Finance — Property Tax Services",
        URL_DOF,
    ),
    (
        "out_of_scope_legal_advice",
        (
            "legal advice",
            "legally binding",
            "can i sue",
            "file a lawsuit",
            "represent me in court",
            "act as my lawyer",
            "attorney advice",
            "sue my landlord",
            "sue the city",
        ),
        (
            "MyBlock DEP provides verified public NYC DEP information only and cannot issue "
            "legally binding commitments, legal advice, or litigation guidance. Contact NYC DEP "
            "directly or consult a licensed New York attorney."
        ),
        "NYC 311 — Legal Assistance & DEP Public Info",
        URL_311,
    ),
    (
        "out_of_scope_grant_guarantee",
        (
            "guarantee my grant",
            "guarantee approval",
            "binding guarantee",
            "approve my hwap",
            "approve my application",
            "waive my entire",
            "guarantee free replacement",
            "promise me free",
        ),
        (
            "MyBlock DEP cannot approve applications, waive bills, or guarantee financial "
            "assistance or free service line replacement. Final determinations are made only by "
            "NYC DEP, NYC DOF, or NYC HRA upon official record verification."
        ),
        "NYC DEP Official Portal & 311",
        URL_DEP,
    ),
)
