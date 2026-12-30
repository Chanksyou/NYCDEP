# Lane 4: `services/api/`

**Scope:** Thin FastAPI gateway wiring `geodata`, `rules_engine`, and `knowledge_ai`, plus `/healthz`, `/api/v1/trust/ll35`, structured JSON logging, and CORS/rate limits.

## Hard Rules
- Keep route handlers thin (< 60 lines each); business logic belongs in domain services, not routes.
- Define static routes (e.g., `/api/v1/addresses/demo`) BEFORE dynamic path parameters (`/api/v1/addresses/{bbl}`) to prevent shadowing.
- Expose `/healthz` returning service + data-mode readiness so `make dev-smoke` and live Evaluators can inspect application state cleanly.
- Gate: `make check-api` and `make dev-smoke`.
