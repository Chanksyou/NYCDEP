# Lane 2: `services/rules_engine/`

**Scope:** 100% deterministic NYC DEP statutory, financial assistance, lead replacement, compliance threshold, and 311 routing calculators.
**Activate Skill:** `.agents/skills/dep-policy-rules/SKILL.md`
**Reference:** `packages/contracts/python/dep_contracts/rules.py`.

## Hard Rules
- **ZERO LLM imports or network calls.** Mechanically enforced by `tools/arch_lint.py`.
- Every decision returns a typed `EligibilityResult` or `ComplianceDecision` with explicit `rule_id`, `citation_url`, `effective_date`, and plain-language rationale.
- Cover all boundary values with unit tests (e.g., 25.0 LF vs 25.1 LF asbestos; 10.0 SF vs 10.1 SF; 4-family vs 5-family HWAP; pre-1961 vs 1961+ LSL).
- Forbidden imports: `services.geodata`, `services.knowledge_ai`, `services.api`, `httpx`, `openai`, `anthropic`, `google.genai`.
- Gate: `make check-rules`.
