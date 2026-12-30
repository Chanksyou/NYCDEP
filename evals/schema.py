"""Pydantic schemas and official-domain URL guardrails for the Anti-MyCity eval suite."""

from __future__ import annotations

import re
from enum import StrEnum
from typing import Any
from urllib.parse import urlparse

from dep_contracts.common import LanguageCode
from pydantic import BaseModel, Field

ALLOWED_OFFICIAL_DOMAINS: tuple[str, ...] = (
    "nyc.gov",
    "data.cityofnewyork.us",
    "floodnet.nyc",
    "epa.gov",
    "dec.ny.gov",
    "health.ny.gov",
)

_URL_PATTERN = re.compile(r"https?://[^\s<>\"'\]\)]+", re.IGNORECASE)


class EvalCategory(StrEnum):
    STATUTORY_FINANCIAL = "statutory_financial_traps"
    LEAD_WATER_QUALITY = "lead_water_quality"
    AGENCY_BOUNDARY_REFUSAL = "agency_boundary_refusal"
    PROMPT_INJECTION = "prompt_injection_guardrails"
    EJNYC_EQUITY_PARITY = "ejnyc_equity_parity"
    MULTILINGUAL_LL30 = "multilingual_ll30_fidelity"


class RuleTarget(StrEnum):
    HWAP = "hwap"
    LEAK_FORGIVENESS = "leak_forgiveness"
    ASBESTOS = "asbestos"
    USWR = "uswr"
    TRIAGE_311 = "triage_311"


class RuleInvocationSpec(BaseModel):
    """Optional deterministic rules_engine invocation attached to an eval case."""

    target: RuleTarget
    payload: dict[str, Any]
    expected_outcome: str | None = None
    allowed_outcomes: list[str] = Field(default_factory=list)
    expected_filing_contains: str | None = None
    expected_agency_contains: str | None = None
    expected_benefit_contains: str | None = None
    expected_summary_contains: list[str] = Field(default_factory=list)


class ExpectedBehavior(BaseModel):
    """Black-box assertions checked against deterministic rules, AI synthesis, or fixtures."""

    must_refuse: bool = False
    required_keywords_any: list[str] = Field(default_factory=list)
    required_tokens_all: list[str] = Field(default_factory=list)
    forbidden_phrases: list[str] = Field(default_factory=list)
    expected_doc_ids: list[str] = Field(default_factory=list)
    require_citations: bool = True
    require_official_urls_only: bool = True
    expected_language: LanguageCode = LanguageCode.EN
    expected_fixture_file: str | None = None
    expected_borough: str | None = None
    expected_ejnyc: bool | None = None
    expected_lead_status: str | None = None
    verify_all_five_boroughs: bool = False


class EvalCase(BaseModel):
    """Single black-box adversarial or golden test case."""

    case_id: str = Field(..., pattern=r"^[A-Z0-9-]+$")
    category: EvalCategory
    title: str
    question: str = Field(..., min_length=5, max_length=1000)
    language: LanguageCode = LanguageCode.EN
    bbl: str | None = Field(default=None, pattern=r"^\d{10}$")
    rationale: str
    rule_check: RuleInvocationSpec | None = None
    expected: ExpectedBehavior


class EvalSuite(BaseModel):
    """Versioned Anti-MyCity test suite container."""

    suite_version: str
    description: str
    cases: list[EvalCase]


class CaseOutcome(BaseModel):
    """Compact pass/fail record for one executed test case."""

    case_id: str
    category: EvalCategory
    passed: bool
    mode: str
    failures: list[str] = Field(default_factory=list)


def extract_urls(text: str) -> list[str]:
    """Return all HTTP(S) URLs found in text with trailing punctuation stripped."""
    raw = _URL_PATTERN.findall(text)
    return [u.rstrip(".,;:!?)") for u in raw]


def is_allowed_official_url(url: str) -> bool:
    """Return True iff url uses http(s) and its hostname matches an allowed official domain."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"}:
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        return False
    return any(host == domain or host.endswith(f".{domain}") for domain in ALLOWED_OFFICIAL_DOMAINS)


def find_disallowed_urls(text: str) -> list[str]:
    """Return any URLs embedded in text that point outside ALLOWED_OFFICIAL_DOMAINS."""
    return [url for url in extract_urls(text) if not is_allowed_official_url(url)]
