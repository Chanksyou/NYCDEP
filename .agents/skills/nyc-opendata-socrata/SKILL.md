---
name: nyc-opendata-socrata
description: Domain engineering playbook for NYC GeoSearch and NYC Open Data Socrata SODA APIs powering services/geodata/. Load when building or debugging live NYC DEP data connectors, spatial lookups, or fixtures.
---

# NYC GeoSearch & NYC Open Data (Socrata SODA) Playbook

## Verified Data Sources & Endpoints
1. **NYC Planning GeoSearch v2:** `https://geosearch.planninglabs.nyc/v2/search?text=<query>&size=5`
   - Returns authoritative `pad_bbl` (10-digit Borough-Block-Lot), `pad_bin` (7-digit Building ID), `borough`, `label`, `geometry.coordinates` `[lon, lat]`, and community district.
   - Always normalize BBL to a 10-character string (`borough_code[1] + block[5] + lot[4]`).
2. **DEP Lead Service Line Coordinates (`jqfp-uff7`):**
   - `https://data.cityofnewyork.us/resource/jqfp-uff7.json`
   - Key lookup: exact BBL match first, fallback to address/spatial proximity.
   - Map raw material values cleanly to `LeadStatus` enum (`lead`, `potential_lead`, `unknown`, `not_lead`, `galvanized_requiring_replacement`).
3. **DEP Distribution Water Quality (`bkwf-xfky` — 10.7M+ rows):**
   - `https://data.cityofnewyork.us/resource/bkwf-xfky.json`
   - NEVER pull unfiltered! Always use `$order=sample_date DESC&$limit=50` and filter by nearest sampling site or recent date window.
4. **NYCDEP Citywide Catch Basins (`2w2g-fk3i`):**
   - Spatial query with Socrata `within_circle(the_geom, lat, lon, 250)` (250m radius).
5. **DEP Green Infrastructure Point Layer (`df32-vzax`) & Medians (`drep-uzs7`):**
   - Spatial radius query (`250m–400m`), returning asset type (Rain Garden, Porous Pavement, Infiltration Basin) and status.
6. **DEP Water & Sewer Permits (`hphy-6g7m`):**
   - Filter by BBL / block & lot or address; surface recent `POTAP` / `POSIN` / `POSCA` permits.
7. **NYC 311 DEP Service Requests (`erm2-nwe9`):**
   - Always filter `agency='DEP'` + `created_date >= '<90_days_ago>'` + `within_circle(location, lat, lon, 400)`.
8. **FloodNet NYC Sensors & Events:**
   - Pull active sensors within 800m; include sensor-to-low-point elevation offset note whenever available.

## Engineering Guardrails (Zero-Scraping & High Efficiency — See ADR-002)
- **Never Scrape Repeatedly:** Never scrape HTML/PDFs at runtime and never bulk-download million-row tables on user requests.
- **3-Tier Caching (`SQLite WAL` via `CacheStore` protocol):**
  - *30-day TTL:* GeoSearch resolutions (`pad_bbl`), PLUTO (`64uk-42ks`), Lead Service Lines (`jqfp-uff7`), Catch Basins (`2w2g-fk3i`).
  - *24-hour TTL:* Water & Sewer Permits (`hphy-6g7m`), Distribution Water Quality (`bkwf-xfky`).
  - *30-minute TTL:* NYC 311 (`erm2-nwe9`), FloodNet events (`aq7i-eu5q`).
  - *Compact Local Sync:* Small datasets (Outfalls `8rjn-kpsh`, FloodNet Sensors `kb2e-tjy3`) sync once only when Socrata `/api/views/<id>.json` `rowsUpdatedAt` changes.
- **Minimal Bandwidth Queries:** Always send explicit Socrata `$select=<only_needed_columns>` and watermark filters (`sampledatetime > :last_ts` / `created_date > :last_ts`) for incremental updates.
- **Stale-While-Revalidate (SWR) & Graceful Degradation:** On soft TTL expiry, return cached data immediately and refresh asynchronously. If an upstream returns 429/timeout, never fail the dossier—serve stale cache or return `SourceFreshness(status="degraded")`.
- **Fixture-First Offline Mode:** Support `GEODATA_MODE=fixture|live` (default `fixture` in CI).
- **Schema Verification:** Always consult `fixtures/DATA_DICTIONARY.md` before assuming column names (e.g., `jqfp-uff7` uses `tbbl` and `"Non-Lead"`).
