# Active Sprint Contract: Stage 0 → Stage 1 Kickoff

## Stage 0 Acceptance Criteria (Frozen Foundation)
- [x] Canonical `AGENTS.md` (<100 lines) with symlinks `CLAUDE.md -> AGENTS.md` and `GEMINI.md -> AGENTS.md`.
- [x] 5 progressive-disclosure domain skills under `.agents/skills/*/SKILL.md`.
- [x] Frozen `packages/contracts/python/dep_contracts/` with deterministic `codegen.py` producing zero-drift `bundle.json` and `packages/contracts/ts/schema.ts`.
- [x] Mechanical `tools/arch_lint.py` enforcing import boundaries, zero LLM calls in `rules_engine`, symlink integrity, and fixture size limits.
- [x] Live-verified 5-borough address fixtures under `fixtures/addresses/` + exact column cheat sheet in `fixtures/DATA_DICTIONARY.md`.
- [x] `make check-stage0` passes cleanly with zero warnings/errors.

## Next Sprint Contract (Stage 1 — 3 Isolated Workstreams)
Before writing Stage 1 code, Generator and Evaluator agree on these verifiable behaviors:
1. **Worktree A (`services/geodata`, `services/rules_engine`, `services/knowledge_ai`, `services/api`):**
   - `GET /api/v1/dossier?query=59-17+Junction+Blvd+Queens` returns a schema-valid `AddressDossier` backed by `ADR-002` tiered SQLite WAL caching (`$select` projection, 30d/24h/30m TTLs, SWR, zero runtime scraping) with graceful degradation if any single Socrata dataset errors.
   - All deterministic rules pass 100% boundary tests (HWAP 1–4 vs 5+ units; ACP-5 <=25 LF & <=10 SF vs ACP-7 >25 LF or >10 SF; USWR >=20,000 sqft soil or >=5,000 sqft impervious; NYPD vs DEP noise triage).
   - `POST /api/v1/ask` returns `CitedAnswer` with verified citation tags only and `refusal_triggered=True` on out-of-scope legal/rent/NYPD queries.
2. **Worktree B (`apps/web`):**
   - Renders 5-borough instant demo chips + MapLibre block map + Dossier cards + deterministic Eligibility Wizard + cited AskDEP panel + LL30 language switcher + LL35 Trust Drawer using ONLY `packages/contracts/ts/schema.ts`.
3. **Worktree C (`evals/` & `governance/` — Different Frontier Model Family):**
   - Independently authors >= 50 Anti-MyCity adversarial cases directly from `corpus/manifest.yaml` and generates `governance/ll35_disclosure.json` + `governance/LL35_DISCLOSURE.md`.
