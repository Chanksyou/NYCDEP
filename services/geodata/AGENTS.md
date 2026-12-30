# Lane 1: `services/geodata/`

**Scope:** Live & fixture data connectors for NYC GeoSearch, NYC Open Data (Socrata SODA), FloodNet, PLUTO, and NYC 311 (`agency=DEP`).
**Activate Skill:** `.agents/skills/nyc-opendata-socrata/SKILL.md`
**Reference:** `fixtures/DATA_DICTIONARY.md` (verified column names) & `packages/contracts/python/dep_contracts/`.

## Hard Rules
- Follow `docs/architecture/ADR-002-efficient-data-caching.md`: **no runtime web scraping**, persistent SQLite WAL cache with tiered TTLs (30d/24h/30m), Socrata `$select` column projection, `rowsUpdatedAt` metadata checks, and stale-while-revalidate.
- Return strictly validated `dep_contracts` Pydantic models (`AddressDossier` sub-models).
- Support `GEODATA_MODE=fixture|live` so CI runs offline deterministically.
- Never crash an entire dossier when one upstream Socrata endpoint fails; serve stale cache or return `SourceFreshness(status="degraded", ...)`.
- Forbidden imports: `services.rules_engine`, `services.knowledge_ai`, `services.api`, any LLM SDK.
- Gate: `make check-geodata`.
