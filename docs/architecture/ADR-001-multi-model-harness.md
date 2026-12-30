# ADR-001: Contract-First, Multi-Frontier-Model Harness Architecture

- **Status:** Accepted (2026-12-30)
- **Context:** MyBlock DEP must deliver high-reliability, public-facing NYC DEP data and policy guidance while enabling multiple frontier AI models (Antigravity/Gemini, Claude Code, OpenAI Codex) to collaborate with minimal token waste and zero "MyCity Chatbot" hallucination risk.

## Decisions
1. **Single Cross-Vendor Entrypoint:** Maintain canonical `AGENTS.md` (<100 lines) symlinked to `CLAUDE.md` and `GEMINI.md`, with domain knowledge isolated into progressive-disclosure `.agents/skills/*/SKILL.md`.
2. **Physical Separation of Facts, Law, and Language:**
   - `services/geodata/` fetches/normalizes live or fixture NYC Open Data.
   - `services/rules_engine/` computes all legal thresholds and financial eligibility deterministically (zero LLM/network imports, AST-enforced).
   - `services/knowledge_ai/` synthesizes plain-language, Local Law 30 multilingual answers locked strictly to verified `[DATA]`, `[RULE]`, and `[DOC]` citations.
3. **Mechanical Boundary Enforcement:** `tools/arch_lint.py` enforces import direction, file size limits (<320 LOC), symlink parity, and fixture size caps with agent-readable `REMEDIATION:` messages.
4. **Controlled Parallelism & Cross-Family Evaluation:** Parallelize reads/research/reviews freely; keep shared-state writes single-threaded and cap parallel coding to 3 non-overlapping worktrees. Only a clean-context top-tier Evaluator (separate model family with live sandbox/browser access) may flip `verified_by_evaluator: true` in `state/feature_list.json`.

## Consequences
- Zero contract drift between Python FastAPI and TypeScript Next.js (`make codegen --check`).
- 100% offline-reproducible CI via verified 5-borough fixtures + `DeterministicMockProvider`.
- Instant clean-context session handoffs via `state/handoff.md` and `state/sprint_contract.md`.
