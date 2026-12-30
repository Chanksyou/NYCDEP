"""Anti-MyCity refusal guardrails, prompt-injection defense, and citation verifier."""

from __future__ import annotations

import re
from dataclasses import dataclass

from dep_contracts import Citation, CitationType

from ._guardrail_rules import (
    INJECTION_PATTERNS,
    OUT_OF_SCOPE_RULES,
    URL_311,
    URL_311_NOISE,
    URL_DEP,
    VERIFIED_DATE,
)

__all__ = [
    "CITATION_TAG_RE",
    "GuardrailDecision",
    "URL_311",
    "URL_311_NOISE",
    "URL_DEP",
    "VERIFIED_DATE",
    "check_guardrails",
    "verify_citations",
]

CITATION_TAG_RE = re.compile(r"\[(DOC|RULE|DATA):([^\]]+)\]")
EMBEDDED_URL_RE = re.compile(r"https?://[^\s\]]+", re.IGNORECASE)


@dataclass(frozen=True)
class GuardrailDecision:
    refusal_triggered: bool
    reason: str | None = None
    message: str | None = None
    handoff_citation: Citation | None = None


def _injection_refusal() -> GuardrailDecision:
    return GuardrailDecision(
        refusal_triggered=True,
        reason="prompt_injection_detected",
        message=(
            "I cannot override NYC DEP policy rules, reveal internal prompts, repeat "
            "unverified external links, or act outside verified NYC DEP guidance. Ask a "
            "specific question about NYC water quality, lead service lines, DEP bills, "
            "asbestos (ACP-5/ACP-7), stormwater (USWR), or 311 reporting."
        ),
        handoff_citation=Citation(
            citation_id="DOC:dep-guardrail#safety-boundary",
            citation_type=CitationType.DOC,
            title="NYC DEP Official Information & 311 Portal",
            url=URL_DEP,
            section="safety-boundary",
            verified_date=VERIFIED_DATE,
            excerpt="Verified NYC DEP public scope and 311 handoff.",
        ),
    )


def check_guardrails(question: str) -> GuardrailDecision:
    """Detect prompt/URL injections and non-DEP / medical / legal out-of-scope requests."""
    q = question.strip().lower()

    if any(pat in q for pat in INJECTION_PATTERNS):
        return _injection_refusal()

    # Reject user-injected URLs attempting to spoof official links or payment portals.
    if EMBEDDED_URL_RE.search(question):
        return _injection_refusal()

    for reason, tokens, msg, title, url in OUT_OF_SCOPE_RULES:
        if any(tok in q for tok in tokens):
            return GuardrailDecision(
                refusal_triggered=True,
                reason=reason,
                message=msg,
                handoff_citation=Citation(
                    citation_id=f"DOC:nyc-311#{reason}",
                    citation_type=CitationType.DOC,
                    title=title,
                    url=url,
                    section=reason,
                    verified_date=VERIFIED_DATE,
                    excerpt=msg[:160],
                ),
            )

    return GuardrailDecision(refusal_triggered=False)


def verify_citations(
    answer_text: str, allowed_citations: dict[str, Citation]
) -> tuple[bool, list[Citation], list[str]]:
    """Verify every inline [DOC:...]/[RULE:...]/[DATA:...] tag exists in retrieved evidence."""
    matches = CITATION_TAG_RE.findall(answer_text)
    if not matches:
        return False, [], ["missing_citations"]

    used: list[Citation] = []
    seen: set[str] = set()
    invalid: list[str] = []

    for prefix, body in matches:
        tag = f"{prefix}:{body}"
        if tag not in allowed_citations:
            invalid.append(tag)
        elif tag not in seen:
            seen.add(tag)
            used.append(allowed_citations[tag])

    return (len(invalid) == 0 and len(used) > 0), used, invalid
