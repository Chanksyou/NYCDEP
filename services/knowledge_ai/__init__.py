"""Lane 3: Curated DEP corpus FTS5 retrieval, citation-locked RAG, and LL30 guardrails."""

from .guardrails import GuardrailDecision, check_guardrails, verify_citations
from .languages import LANGUAGE_PACKS, LanguagePack, get_language_pack
from .providers import (
    DeterministicMockProvider,
    EvidenceBundle,
    LLMProvider,
    OpenAICompatibleProvider,
    get_provider,
)
from .retriever import CorpusRetriever, RetrievedPassage
from .rule_router import route_deterministic_rules
from .synthesizer import DEPSynthesizer

__all__ = [
    "LANGUAGE_PACKS",
    "CorpusRetriever",
    "DEPSynthesizer",
    "DeterministicMockProvider",
    "EvidenceBundle",
    "GuardrailDecision",
    "LLMProvider",
    "LanguagePack",
    "OpenAICompatibleProvider",
    "RetrievedPassage",
    "check_guardrails",
    "get_language_pack",
    "get_provider",
    "route_deterministic_rules",
    "verify_citations",
]
