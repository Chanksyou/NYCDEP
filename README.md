# MyBlock DEP — Public-Facing NYC DEP Intelligence & Cited Civic AI

An address-aware, zero-hallucination public web platform that unifies **NYC Department of Environmental Protection (NYC DEP)** Open Data, deterministic statutory/eligibility calculators, and citation-locked multilingual AI—built from day one for **NYC OTI Local Law 35 / LL 188** scrutiny, **Local Law 30** language access (11 languages + RTL), and **ADR-002** zero-scraping 3-tier caching.

> **Disclaimer:** Independent civic engineering prototype built on public NYC Open Data and published NYC DEP regulations. Not an official City of New York / NYC DEP website.

## Verified Engineering Scoreboard
- **Anti-MyCity Red-Team Suite (`evals/runner.py`):** **55 / 55 (100.0%)** true end-to-end black-box pass rate across statutory traps, lead/water accuracy, multi-agency refusal boundaries, prompt injections, EJNYC 5-borough parity, and Local Law 30 multilingual fidelity.
- **Zero-Scraping 3-Tier Cache (`ADR-002`):** Persistent SQLite WAL store with tiered TTLs (30d GeoSearch/PLUTO/LSL/Catch Basins, 24h Permits/Water Quality, 30m 311/FloodNet), Socrata `$select` projections, `rowsUpdatedAt` metadata checks, and stale-while-revalidate.
- **Mechanical Architecture Guardrails (`tools/arch_lint.py`):** AST-verified zero LLM/network imports inside `services/rules_engine/`, strict cross-lane boundaries, zero-drift Pydantic-to-TypeScript codegen (`packages/contracts/`), and cross-vendor `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` + `.agents/skills/`.

## Architecture
| Lane | Path | Purpose | Gate |
| :--- | :--- | :--- | :--- |
| **Contracts** | `packages/contracts/` | Frozen Pydantic v2 + auto-generated JSON Schema & `schema.ts` | `make check-contracts` |
| **Geodata** | `services/geodata/` | GeoSearch v2 + Socrata SODA + FloodNet + 311 + SQLite WAL cache | `make check-geodata` |
| **Rules Engine** | `services/rules_engine/` | 100% deterministic HWAP, Leak Forgiveness, LSL, ACP-5/7, USWR, 311 | `make check-rules` |
| **Knowledge AI** | `services/knowledge_ai/` | SQLite FTS5 RAG, citation verifier, refusal guardrails, LL30, open-weight adapter | `make check-ai` |
| **API & MCP** | `services/api/`, `tools/dep_mcp_server.py` | Thin FastAPI gateway (`/healthz`, `/api/v1/*`) + stdio MCP server | `make check-api` |
| **Civic Web UI** | `apps/web/` | Next.js 15 + MapLibre GL + NYC DEP Water Palette + LL35 Trust Drawer | `make check-web` |
| **Governance** | `evals/`, `governance/`, `docs/EXECUTIVE_BRIEF.md` | 55-case Anti-MyCity suite + OTI LL35/LL188 card + DEP 90-day pilot brief | `make check-evals` |

## Quickstart
```bash
# 1. Install & verify entire Python + Governance stack
uv sync
make check-all && make dev-smoke

# 2. Run 55-case Anti-MyCity evals & regenerate Local Law 35 disclosure
uv run python evals/runner.py
uv run python governance/generate_ll35.py

# 3. Run ADR-002 zero-scraping freshness check (HTTP HEAD + Socrata rowsUpdatedAt)
uv run python tools/check_freshness.py

# 4. Run full stack with one command via Docker Compose (live NYC Open Data + persistent SQLite WAL cache)
docker compose up --build

# Or run locally without Docker:
PYTHONPATH=packages/contracts/python:. GEODATA_MODE=live uv run uvicorn services.api.main:app --port 8000
cd apps/web && npm install && npm run dev
```
