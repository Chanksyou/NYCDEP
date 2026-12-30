# Session Handoff (Keep < 50 Lines)

- **Last Updated:** 2026-12-30
- **Current Stage:** Live Public Cloud Run Deployment + Interactive DEP Geospatial Layers (`us-east1`)
- **Live Public URLs (Google Cloud Run, `us-east1`):**
  - Custom Web App URL: `https://myblock-dep.cloud.run` (default: `https://myblock-dep-web-794838783182.us-east1.run.app`)
  - FastAPI Backend: `https://myblock-dep-api-794838783182.us-east1.run.app`
- **Resident homepage and drinking water (branch, pending release)**
  - Address lookups reject demo substitutions. Trust & Data displays retrieval dates and partial failures. The new water guide labels borough samples, offers six symptom paths and links to NYC311.
  - Leak screening now requires verification. HWAP no longer presumes owner or HEAP status.
  - Live smoke check for 59-17 Junction Blvd returned all 11 sources. Continue to validate real-world coverage and translated guidance.
- **Recent Upgrade (Interactive DEP Map Layers):**
  - Extended `dep_contracts` (`CatchBasinPoint`, `FloodNetSensorSummary.coordinates`, `OutfallSummary.coordinates`) with zero-drift TS codegen.
  - Wired real NYC Open Data coordinates across all 4 DEP asset layers (up to 30 Catch Basins within 250 m, up to 15 Green Infrastructure rain gardens, FloodNet sensors with peak storm depths, and waterfront DEP Outfalls).
  - Upgraded MapLibre GL with native GeoJSON overlays (250 m Catch Basin radius + parcel-to-outfall drainage vector), auto-fit layer framing, live count dock, and frosted-glass DEP Asset Inspector card.
- **Verified Gates (All Green):**
  - `make check-all`: **PASS** (102 pytest tests, strict `mypy`, `ruff`, `arch_lint`, zero-drift codegen)
  - `make check-web`: **PASS** (`tsc --noEmit`, `eslint --max-warnings=0`, 12/12 Vitest, `next build`)

## Next Recommended Action
Portfolio & NYC DEP outreach polish (deep links, 1-page printable dossier, live README) or clean-context cross-model evaluation of `https://myblock-dep.cloud.run`.
