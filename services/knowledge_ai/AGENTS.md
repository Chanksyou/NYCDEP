# Lane 3: `services/knowledge_ai/`

**Scope:** Curated DEP corpus retrieval, strict inline citation locking, Anti-MyCity refusal guardrails, Local Law 30 multilingual output, and swappable LLM adapters.
**Activate Skill:** `.agents/skills/grounded-rag-citations/SKILL.md`
**Reference:** `corpus/manifest.yaml` & `packages/contracts/python/dep_contracts/ai.py`.

## Hard Rules
- Never override outputs from `services/rules_engine/`; synthesize and cite them as immutable `[RULE:<id>]` truth.
- Run deterministic post-generation citation validation before returning `CitedAnswer`.
- Always support `LLM_PROVIDER=mock` (`DeterministicMockProvider`) so offline CI and red-team regression tests run deterministically with zero API keys.
- Never log raw user addresses or free-text queries to disk (zero-PII).
- Gate: `make check-ai`.
