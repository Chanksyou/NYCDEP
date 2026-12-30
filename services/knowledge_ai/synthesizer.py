"""Citation-locked DEP synthesizer combining deterministic rules, dossier facts, and FTS5 RAG."""

from __future__ import annotations

from dep_contracts import (
    AddressDossier,
    AskDEPRequest,
    Citation,
    CitationType,
    CitedAnswer,
    LanguageCode,
    Triage311Input,
)

from services.rules_engine import triage_311

from .guardrails import URL_311, VERIFIED_DATE, check_guardrails, verify_citations
from .languages import get_language_pack
from .providers import EvidenceBundle, LLMProvider, get_provider
from .retriever import CorpusRetriever
from .rule_router import RuleOutput, route_deterministic_rules

MIN_RETRIEVAL_CONFIDENCE = 0.15


def _extract_dossier_facts(dossier: AddressDossier | None) -> list[tuple[str, str, Citation]]:
    """Turn verified AddressDossier fields into citeable [DATA:<source_id>] facts."""
    if dossier is None:
        return []
    facts: list[tuple[str, str, Citation]] = []
    addr = dossier.address

    lsl = dossier.lead_service_line
    facts.append(
        (
            "DATA:jqfp-uff7",
            (
                f"For {addr.normalized_label} (BBL {addr.bbl}), DEP records list the service "
                f"line as '{lsl.status.value}' (raw material: {lsl.raw_material or 'Unknown'})."
            ),
            Citation(
                citation_id="DATA:jqfp-uff7",
                citation_type=CitationType.DATA,
                title="DEP Lead Service Line Coordinates (jqfp-uff7)",
                url="https://data.cityofnewyork.us/resource/jqfp-uff7.json",
                section=f"tbbl={addr.bbl}",
                verified_date=VERIFIED_DATE,
                excerpt=f"status={lsl.status.value}, raw_material={lsl.raw_material}",
            ),
        )
    )

    if dossier.water_quality.latest_readings:
        r0 = dossier.water_quality.latest_readings[0]
        facts.append(
            (
                "DATA:bkwf-xfky",
                (
                    f"Latest {addr.borough.value} distribution sample at station "
                    f"{dossier.water_quality.nearest_station}: {r0.analyte} = "
                    f"{r0.value} {r0.units or ''} ({r0.sample_datetime})."
                ).strip(),
                Citation(
                    citation_id="DATA:bkwf-xfky",
                    citation_type=CitationType.DATA,
                    title="DEP Distribution Water Quality (bkwf-xfky)",
                    url="https://data.cityofnewyork.us/resource/bkwf-xfky.json",
                    section=f"station={r0.site_station}",
                    verified_date=VERIFIED_DATE,
                    excerpt=f"{r0.analyte}: {r0.value} {r0.units or ''}".strip(),
                ),
            )
        )

    facts.append(
        (
            "DATA:2w2g-fk3i",
            (
                f"There are {dossier.catch_basins.nearby_count_250m} DEP catch basins within "
                f"250m and {dossier.complaints_311.total_90d_within_400m} DEP 311 requests "
                "within 400m over the last 90 days."
            ),
            Citation(
                citation_id="DATA:2w2g-fk3i",
                citation_type=CitationType.DATA,
                title="NYCDEP Catch Basins (2w2g-fk3i) & 311 Telemetry",
                url="https://data.cityofnewyork.us/resource/2w2g-fk3i.json",
                section=f"bbl={addr.bbl}",
                verified_date=VERIFIED_DATE,
                excerpt=f"catch_basins_250m={dossier.catch_basins.nearby_count_250m}",
            ),
        )
    )
    return facts


def _build_refusal(
    language: LanguageCode,
    reason: str,
    message: str,
    citation: Citation,
    provider_name: str,
    rules: list[RuleOutput] | None = None,
) -> CitedAnswer:
    pack = get_language_pack(language)
    answer_text = (
        f"{pack.refusal_prefix} {message} [{citation.citation_id}]\n"
        f"{pack.handoff_note}"
    )
    return CitedAnswer(
        answer=answer_text,
        language=language,
        refusal_triggered=True,
        refusal_reason=reason,
        citations=[citation],
        deterministic_rules_invoked=rules or [],
        confidence_score=0.0,
        provider_used=provider_name,
        verified_citations_only=True,
    )


class DEPSynthesizer:
    """Rule-first, citation-locked NYC DEP question answering engine."""

    def __init__(
        self,
        retriever: CorpusRetriever | None = None,
        provider: LLMProvider | None = None,
    ) -> None:
        self.retriever = retriever if retriever is not None else CorpusRetriever()
        self.provider = provider if provider is not None else get_provider()

    def answer(
        self, request: AskDEPRequest, dossier: AddressDossier | None = None
    ) -> CitedAnswer:
        """Answer a resident/business DEP question with strict inline citation verification."""
        guard = check_guardrails(request.question)
        if guard.refusal_triggered and guard.handoff_citation is not None:
            invoked: list[RuleOutput] = []
            if guard.reason == "out_of_scope_nypd_neighbor_noise":
                invoked.append(triage_311(Triage311Input(issue_category=request.question)))
            return _build_refusal(
                language=request.language,
                reason=guard.reason or "out_of_scope",
                message=guard.message or "This request is outside NYC DEP jurisdiction.",
                citation=guard.handoff_citation,
                provider_name=self.provider.provider_name,
                rules=invoked,
            )

        rules = route_deterministic_rules(request.question, dossier)
        passages = self.retriever.retrieve(request.question, top_k=4)
        data_facts = _extract_dossier_facts(dossier)

        top_score = passages[0].score if passages else 0.0
        if not rules and not data_facts and top_score < MIN_RETRIEVAL_CONFIDENCE:
            fallback_cit = Citation(
                citation_id="DOC:nyc-311#low-confidence",
                citation_type=CitationType.DOC,
                title="NYC 311 & NYC DEP Customer Service",
                url=URL_311,
                section="low-confidence",
                verified_date=VERIFIED_DATE,
                excerpt="Insufficient verified NYC DEP evidence to answer safely.",
            )
            return _build_refusal(
                language=request.language,
                reason="low_retrieval_confidence",
                message=(
                    "I do not have enough verified NYC DEP policy evidence to answer this "
                    "question reliably without guessing. Please contact NYC 311 or visit "
                    "nyc.gov/dep for official guidance."
                ),
                citation=fallback_cit,
                provider_name=self.provider.provider_name,
            )

        allowed: dict[str, Citation] = {}
        for rule in rules:
            for cit in rule.citations:
                allowed[cit.citation_id] = cit
        for tag, _, cit in data_facts:
            allowed[tag] = cit
        for p in passages:
            allowed[p.citation_id] = Citation(
                citation_id=p.citation_id,
                citation_type=CitationType.DOC,
                title=p.title,
                url=p.url,
                section=p.section,
                verified_date=p.verified_date,
                excerpt=p.text[:180],
            )

        bundle = EvidenceBundle(
            question=request.question,
            language=request.language,
            passages=passages,
            rules=rules,
            data_facts=data_facts,
        )
        raw_answer = self.provider.generate(bundle)

        ok, used_citations, invalid_tags = verify_citations(raw_answer, allowed)
        if not ok:
            fallback_cit = Citation(
                citation_id="DOC:nyc-311#citation-verification-failed",
                citation_type=CitationType.DOC,
                title="NYC 311 & NYC DEP Official Policy",
                url=URL_311,
                section="citation-verification-failed",
                verified_date=VERIFIED_DATE,
                excerpt=f"Blocked unverified citations: {', '.join(invalid_tags[:3])}",
            )
            return _build_refusal(
                language=request.language,
                reason="citation_verification_failed",
                message=(
                    "MyBlock DEP blocked a draft response because one or more citations could "
                    "not be verified against official DEP rules or records. Please contact "
                    "NYC 311 or nyc.gov/dep."
                ),
                citation=fallback_cit,
                provider_name=self.provider.provider_name,
                rules=rules,
            )

        confidence = 0.98 if rules else round(max(top_score, 0.75 if data_facts else 0.0), 4)
        return CitedAnswer(
            answer=raw_answer,
            language=request.language,
            refusal_triggered=False,
            refusal_reason=None,
            citations=used_citations,
            deterministic_rules_invoked=rules,
            confidence_score=confidence,
            provider_used=self.provider.provider_name,
            verified_citations_only=True,
        )
