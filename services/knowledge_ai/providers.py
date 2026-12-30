"""Swappable LLMProvider protocol with DeterministicMockProvider and OpenAICompatibleProvider."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

import httpx
from dep_contracts import (
    Citation,
    ComplianceDecision,
    EligibilityResult,
    LanguageCode,
    Triage311Result,
)

from .languages import get_language_pack
from .retriever import RetrievedPassage

RuleOutput = EligibilityResult | ComplianceDecision | Triage311Result


@dataclass(frozen=True)
class EvidenceBundle:
    question: str
    language: LanguageCode
    passages: list[RetrievedPassage]
    rules: list[RuleOutput]
    data_facts: list[tuple[str, str, Citation]]


class LLMProvider(Protocol):
    """Sovereign, swappable LLM adapter protocol."""

    @property
    def provider_name(self) -> str: ...

    def generate(self, bundle: EvidenceBundle) -> str: ...


class DeterministicMockProvider:
    """Zero-network, 100% reproducible grounded synthesizer with Local Law 30 framing."""

    @property
    def provider_name(self) -> str:
        return "deterministic-mock-v1"

    def generate(self, bundle: EvidenceBundle) -> str:
        pack = get_language_pack(bundle.language)
        lines: list[str] = [pack.answer_header]

        for rule in bundle.rules:
            tag = f"[RULE:{rule.rule_id}]"
            if isinstance(rule, EligibilityResult):
                benefit = f" ({rule.estimated_benefit})" if rule.estimated_benefit else ""
                lines.append(
                    f"- {pack.rule_prefix} — {rule.program_name}: {rule.summary}{benefit} {tag}"
                )
                if rule.next_steps:
                    lines.append(f"  Next step: {rule.next_steps[0]} {tag}")
            elif isinstance(rule, ComplianceDecision):
                lines.append(
                    f"- {pack.rule_prefix} — {rule.required_filing}: {rule.summary} {tag}"
                )
                if rule.next_steps:
                    lines.append(f"  Next step: {rule.next_steps[0]} {tag}")
            elif isinstance(rule, Triage311Result):
                lines.append(
                    f"- {pack.rule_prefix} — {rule.responsible_agency} ({rule.channel_name}): "
                    f"{rule.summary} {tag}"
                )

        for tag, sentence, _ in bundle.data_facts[:3]:
            lines.append(f"- {pack.data_prefix}: {sentence} [{tag}]")

        max_docs = 2 if bundle.rules else 3
        for passage in bundle.passages[:max_docs]:
            snippet = passage.text.splitlines()[0].strip()
            lines.append(
                f"- {pack.doc_prefix} ({passage.title}): {snippet} [{passage.citation_id}]"
            )

        return "\n".join(lines)


class OpenAICompatibleProvider:
    """Adapter for local Ollama / vLLM open-weight or cloud OpenAI-compatible endpoints."""

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 20.0,
    ) -> None:
        raw_base = base_url if base_url is not None else os.getenv(
            "LLM_BASE_URL", "http://localhost:11434/v1"
        )
        self._base_url = raw_base.rstrip("/")
        self._api_key = api_key if api_key is not None else os.getenv("LLM_API_KEY", "ollama")
        self._model = model if model is not None else os.getenv("LLM_MODEL", "llama3.1:8b")
        self._timeout = timeout_seconds

    @property
    def provider_name(self) -> str:
        return f"openai-compat:{self._model}"

    def _build_evidence_prompt(self, bundle: EvidenceBundle) -> str:
        pack = get_language_pack(bundle.language)
        parts: list[str] = [
            f"Respond in {pack.name} ({bundle.language.value}) at a 6th-8th grade reading level.",
            "Preserve exact official NYC form names (ACP-5, ACP-7, HWAP, 311, SWPPP) untranslated.",
            "NEVER override [RULE:...] outputs. Cite EVERY factual claim using ONLY the exact "
            "brackets provided below ([RULE:...], [DATA:...], or [DOC:...]).",
            "",
            "IMMUTABLE DETERMINISTIC RULES:",
        ]
        for rule in bundle.rules:
            parts.append(f"[RULE:{rule.rule_id}] {rule.summary}")
        parts.append("")
        parts.append("VERIFIED ADDRESS DATA:")
        for tag, sentence, _ in bundle.data_facts:
            parts.append(f"[{tag}] {sentence}")
        parts.append("")
        parts.append("CURATED NYC DEP POLICY EXCERPTS:")
        for p in bundle.passages:
            parts.append(f"[{p.citation_id}] {p.title}: {p.text}")
        return "\n".join(parts)

    def generate(self, bundle: EvidenceBundle) -> str:
        payload = {
            "model": self._model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": self._build_evidence_prompt(bundle)},
                {"role": "user", "content": bundle.question},
            ],
        }
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=self._timeout) as client:
            resp = client.post(
                f"{self._base_url}/chat/completions", json=payload, headers=headers
            )
            resp.raise_for_status()
            data = resp.json()
        return str(data["choices"][0]["message"]["content"]).strip()


def get_provider() -> LLMProvider:
    """Select LLM provider from LLM_PROVIDER env var (defaults to DeterministicMockProvider)."""
    kind = os.getenv("LLM_PROVIDER", "mock").strip().lower()
    if kind in ("openai", "openai_compat", "ollama", "vllm"):
        return OpenAICompatibleProvider()
    return DeterministicMockProvider()
