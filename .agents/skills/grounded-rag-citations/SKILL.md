---
name: grounded-rag-citations
description: Architecture and safety standards for citation-locked RAG, refusal guardrails, and Local Law 30 multilingual support in services/knowledge_ai/. Load when working on retrieval, synthesis, or model adapters.
---

# Grounded RAG & Anti-MyCity Safety Playbook

## Core Safety Contract (Never Violate)
1. **Strict Grounding:** Every factual or regulatory sentence in `CitedAnswer.answer` MUST map to either:
   - A verified field from the live `AddressDossier` (tagged `[DATA:<source_id>]`),
   - A deterministic output from `services/rules_engine/` (tagged `[RULE:<rule_id>]`), or
   - A curated passage in `corpus/` listed in `corpus/manifest.yaml` (tagged `[DOC:<doc_id>#<section>]`).
2. **Mandatory Refusal Fallback:** If retrieval top score falls below confidence threshold OR the user asks for legal counsel, guaranteed grant approval, non-DEP agency rules (e.g., HPD rent stabilization, DOB structural zoning, NYPD residential noise), return `refusal_triggered=True` with a clear plain-language boundary message and official link to `311` / `nyc.gov/dep`.
3. **Deterministic Delegation:** Whenever intent matches financial assistance (HWAP/Leak Forgiveness), asbestos footage (ACP-5/ACP-7), USWR square footage, or 311 routing, invoke `services/rules_engine/` FIRST and treat its output as immutable truth that the LLM may only explain in plain language—never override.
4. **Post-Generation Citation Verifier:** Before returning `CitedAnswer`, run a deterministic validator confirming every `[DOC:...]` / `[RULE:...]` / `[DATA:...]` tag exists in the retrieved evidence bundle. If verification fails, strip/retry or trigger safe refusal.

## Model Adapter Design (Sovereignty & Testing Ready)
- Implement a clean `LLMProvider` protocol in `services/knowledge_ai/providers.py` supporting:
  1. `DeterministicMockProvider` (default in CI — zero network, 100% reproducible).
  2. `OpenAICompatibleProvider` (works with **Ollama / vLLM open-weight models** for US-hosted NYC Council compliance as well as OpenAI/Gemini OpenAI-compat endpoints).
  3. `GeminiProvider` / `AnthropicProvider` via environment variables only (never hardcoded secrets).

## Local Law 30 Language Access
- Support NYC's designated top languages (`en`, `es`, `zh-Hans`, `ru`, `bn`, `ht`, `ko`, `ar`, `ur`, `fr`, `pl`).
- Preserve exact official form names (`ACP-5`, `ACP-7`, `HWAP`, `311`, `SWPPP`) and URLs untranslated alongside plain-language explanations targeting a 6th–8th grade reading level.
