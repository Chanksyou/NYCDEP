# MyBlock DEP — Agent & Harness Map

**Mission:** Public-facing, address-aware NYC Department of Environmental Protection (NYC DEP) intelligence platform combining live NYC Open Data, deterministic statutory/eligibility rules, and citation-locked multilingual AI—built to pass NYC OTI Local Law 35 / LL 188 scrutiny and eliminate "MyCity Chatbot" hallucination modes.

## Non-Negotiable Architecture Rules (Mechanically Enforced by `tools/arch_lint.py`)
1. **Contracts First:** All cross-boundary schemas live ONLY in `packages/contracts/python/dep_contracts/`. Run `make codegen` to regenerate `packages/contracts/ts/schema.ts`. Never hand-edit generated TS types.
2. **Strict Separation of Facts, Law, and Language:**
   - `services/geodata/` → Live/fixture NYC Open Data & GeoSearch facts only.
   - `services/rules_engine/` → **100% deterministic** Python eligibility & legal threshold rules. **Zero LLM imports allowed.**
   - `services/knowledge_ai/` → Citation-locked RAG, refusal guardrails, and Local Law 30 multilingual synthesis.
   - `services/api/` → Thin FastAPI wiring layer + `/healthz` + structured JSON logs.
3. **Single-Writer Discipline:** Shared files (`packages/contracts/`, `Makefile`, `pyproject.toml`, `state/`) have ONE writer at a time. Parallel work happens only across non-overlapping lanes or git worktrees.
4. **Cross-Model Clean-Context Verification:** The Generator model never marks `verified: true` in `state/feature_list.json`. Only a clean-context Evaluator (ideally a different top-tier model family with sandbox/browser access) may flip `verified: true`.
5. **Zero PII & Small Files:** Never log or store personal resident info. Keep source files modular (< 300 LOC). Never commit raw multi-MB CSVs; use trimmed `fixtures/`.
6. **Model-Tier Cost Routing (`ADR-003`):** Delegate well-specified, contract-locked tasks with deterministic `make check-*` gates (boilerplate, CI/Docker, CSS tweaks, lookups, scripted QA) to **fast/low-cost models** (`flash` / `Haiku` / `mini`), escalating after 2 failures. Reserve **top-tier frontier models** for architecture, policy guardrails, red-teaming, and **Clean-Context Final Evaluation**.

## Directory & Lane Ownership
| Path | Lane / Purpose | Matching Skill (`.agents/skills/`) | Gate Command |
| :--- | :--- | :--- | :--- |
| `packages/contracts/` | Frozen Pydantic v2 + generated TS schemas | *(Root)* | `make check-contracts` |
| `services/geodata/` | GeoSearch + Socrata SODA + FloodNet + 311 | `nyc-opendata-socrata` | `make check-geodata` |
| `services/rules_engine/` | HWAP, Leak Forgiveness, LSL, ACP-5/7, USWR, 311 | `dep-policy-rules` | `make check-rules` |
| `services/knowledge_ai/` | Cited RAG, refusal guardrails, LL30 languages | `grounded-rag-citations` | `make check-ai` |
| `services/api/` | Thin FastAPI gateway + `/healthz` + MCP bridge | *(Root)* | `make check-api` |
| `apps/web/` | Next.js + Tailwind + MapLibre + Trust Drawer | `civic-map-frontend` | `make check-web` |
| `evals/` & `governance/` | 50+ Anti-MyCity tests + OTI LL35/LL188 card | `nyc-ai-governance-ll35` | `make check-evals` |
| `tools/` | `arch_lint.py`, `dep_mcp_server.py`, scripts | *(Root)* | `make check-arch` |
| `state/` | `feature_list.json`, `sprint_contract.md`, `handoff.md` | *(Root)* | — |

## Fast Commands (Quiet, Token-Compact Output)
- `make check-stage0` — Verify contracts, TS codegen drift, and architectural boundaries.
- `make check-arch` — Run mechanical AST import & hygiene linter with remediation hints.
- `make check-contracts` — Validate Pydantic schemas and verify TS codegen has zero drift.
- `make check-all` — Run full repository verification across all lanes.
- `make dev-smoke` — Boot ephemeral API + health verification for live Evaluator QA.

## Session Start / Reset Protocol
1. Read `state/handoff.md` (<50 lines) and `state/feature_list.json`.
2. Read the scoped `AGENTS.md` inside your assigned lane ONLY.
3. Activate ONLY the `.agents/skills/<name>/SKILL.md` for your lane.
4. Before finishing, run your lane's `make check-*` gate and update `state/handoff.md`.
