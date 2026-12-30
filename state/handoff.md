# Session Handoff (Keep < 50 Lines)

- **Last Updated:** 2026-12-30
- **Current Stage:** Public Google Cloud Run Deployment (`us-east1`) — LIVE & VERIFIED
- **Live Public URLs (Google Cloud Run, `us-east1`):**
  - Web App (Next.js + same-origin `/api/*` proxy): `https://myblock-dep-web-794838783182.us-east1.run.app`
  - FastAPI Backend (live NYC GeoSearch + Socrata + deterministic rules + citation-locked AI): `https://myblock-dep-api-794838783182.us-east1.run.app`
- **Verified Gates (All Green):**
  - `make check-all`: **PASS** (95 pytest tests, strict `mypy`, `ruff`, `arch_lint`, zero-drift TS codegen)
  - `uv run python evals/runner.py`: **55/55 (100.0%)** end-to-end Anti-MyCity black-box suite
  - `make check-web`: **PASS** (`tsc --noEmit`, `eslint --max-warnings=0`, 5/5 Vitest, `next build`)
  - Live Cloud Run verification: `Ready: True` on both services; HTTP 200 on `/` HTML, `/api/v1/dossier` live NYC Open Data, and `/api/v1/ask` citation-locked refusal guardrails.

## Next Recommended Action
Optionally map a free `<subdomain>.cloud.run` custom URL (e.g., `myblock-dep.cloud.run`), connect an optional live LLM API key (`LLM_PROVIDER=openai_compatible`), or have a clean-context Evaluator flip `verified_by_evaluator: true` in `state/feature_list.json`.
