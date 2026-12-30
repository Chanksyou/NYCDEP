# ADR-002: Zero-Scraping, 3-Tier Efficient Data & Caching Strategy

- **Status:** Accepted (2026-12-30)
- **Goal:** Eliminate repeated web scraping and redundant per-request NYC Open Data calls while keeping public NYC DEP telemetry accurate, fast (<50ms on cache hit), and rate-limit safe.

## 3-Tier Data Freshness & Sync Architecture

| Tier | Datasets / Sources | Update Cadence | Ingestion & Caching Strategy |
| :--- | :--- | :--- | :--- |
| **Tier 1: Policy Corpus & Rules** | `corpus/manifest.yaml` (9 official DEP manuals/rules) + `services/rules_engine/` | Quarterly / Yearly | **Zero runtime scraping.** Store curated Markdown chunks + local SQLite FTS5 index built at deploy time. Weekly scheduled `HTTP HEAD` (`ETag` / `Last-Modified` / `Content-Length`) check alerts only when an upstream `nyc.gov/dep` document actually changes. |
| **Tier 2A: Compact Reference Layers** | Outfalls (`8rjn-kpsh`, ~500 rows), FloodNet Sensors (`kb2e-tjy3`, ~450 rows), Green Infra (`df32-vzax`), recent Borough Water Quality (`bkwf-xfky`, latest 500 rows/borough) | Biweekly / Monthly / Daily | **Metadata-gated delta sync.** Check Socrata `/api/views/<id>.json` (`rowsUpdatedAt`, ~2 KB) before downloading. Store compact trimmed tables in a local **SQLite (WAL mode)** cache (`data/cache/myblock_dep.sqlite`) queried in <2ms with zero upstream calls per user. |
| **Tier 2B: Huge Parcel/Event Tables** | Lead Service Lines (`jqfp-uff7`, ~800k rows), PLUTO (`64uk-42ks`, ~850k rows), Catch Basins (`2w2g-fk3i`, ~150k rows), Permits (`hphy-6g7m`), NYC 311 (`erm2-nwe9`) | Annual / Weekly / Daily | **Targeted `$select` + Persistent Cache + Stale-While-Revalidate (SWR).** Never bulk-scrape. On cold BBL/spatial-grid miss, fetch only required columns via `$select` and cache in SQLite with tier-specific TTLs: **30 days** (GeoSearch, PLUTO, LSL, Catch Basins), **24 hours** (Permits, Water Quality), **30 minutes** (NYC 311, FloodNet events). Serve cached data immediately on soft expiry and refresh asynchronously. |

## Incremental Watermark Rule (for Time-Series Feeds)
- For `bkwf-xfky` (10.7M+ Water Quality rows) and `erm2-nwe9` (311 DEP complaints), scheduled syncs MUST pass a **high-water mark filter** (`sampledatetime > :last_ts` / `created_date > :last_ts`) so each refresh pulls only dozens of newly added rows instead of re-scanning historical data.

## Consequences
- **95%+ reduction in upstream API calls** under real user traffic.
- **Zero HTML/PDF scraping in the request path.**
- **Predictable sub-50ms warm latency** and full resilience against NYC Open Data 429s or outages.
- **Clean cloud upgrade path:** Local SQLite cache swaps cleanly to Postgres/PostGIS or Firestore/Redis via a tiny `CacheStore` protocol.
