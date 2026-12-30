# MyBlock DEP — Public-Facing NYC DEP Intelligence & Cited Civic AI

An address-aware, zero-hallucination public web platform that unifies live **NYC Department of Environmental Protection (NYC DEP)** Open Data, deterministic policy/eligibility calculators, and citation-locked multilingual AI—designed from day one for **NYC Local Law 35 / LL 188** transparency and **multi-frontier-model** engineering.

## Architecture Highlights
- **Contract-First (`packages/contracts/`):** Single source of truth in Pydantic v2 with automated JSON Schema & TypeScript generation (`make codegen`, zero-drift CI).
- **Strict Separation of Facts, Law, and Language:**
  - `services/geodata/` — Live/fixture NYC GeoSearch + NYC Open Data (Socrata SODA) + FloodNet + 311 connectors.
  - `services/rules_engine/` — 100% deterministic statutory & financial eligibility rules (zero LLM imports, mechanically enforced).
  - `services/knowledge_ai/` — Citation-locked RAG, refusal guardrails, open-weight/mock provider adapters, and Local Law 30 multilingual output.
  - `services/api/` — Thin FastAPI gateway + `/healthz` + structured JSON logs.
  - `apps/web/` — Public Next.js + MapLibre GL civic interface + Local Law 35 Trust Drawer.
  - `evals/` & `governance/` — Independent 50+ case Anti-MyCity adversarial suite & OTI Local Law 35 / LL 188 disclosure card.
- **Cross-Vendor Agent Harness:** Canonical [`AGENTS.md`](./AGENTS.md) (symlinked to `CLAUDE.md` and `GEMINI.md`), progressive-disclosure [`.agents/skills/`](./.agents/skills/), mechanical AST linter (`tools/arch_lint.py`), and cross-session `state/` handoff files.

## Quickstart (Stage 0)
```bash
uv sync
make check-stage0
```
