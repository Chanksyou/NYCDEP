# NYC Public-Sector AI Transparency & Impact Disclosure — MyBlock DEP

> **Statutory Alignment:** NYC Local Law 35 of 2022 (OTI Annual AI Tools Report), NYC Local Law 188 of 2025 (Citywide AI Transparency Registry), NYC Local Law 195 of 2025 (Office of Algorithmic Accountability Impact Assessment), and NYC Local Law 30 of 2017 (Language Access).
> **Machine-Readable Companion:** `governance/ll35_disclosure.json` (validated against `dep_contracts.LL35ModelCard`).

## 1. Tool Identity & Material Public Impact Classification

| Field | Disclosure Value |
| :--- | :--- |
| **Tool Name** | MyBlock DEP — Address-Aware NYC DEP Civic Intelligence Platform |
| **Target Agency** | NYC Department of Environmental Protection (DEP) |
| **Material Public Impact (LL35/LL188)** | `Yes — Public-facing tool creating/transforming public guidance` |
| **Corpus Last Verified** | `2026-12-30` |
| **Open-Weight Compatible** | `Yes` |
| **US Data Residency Enforced** | `Yes` |
| **Personal Resident Info (PII) Stored** | `No — Zero PII persisted or sent to training pipelines` |

## 2. Public Purpose

Provide New York City residents, property owners, tenants, and contractors with plain-language, multilingual (Local Law 30) access to parcel-level NYC DEP environmental telemetry (Lead Service Lines, Water Quality, FloodNet, Catch Basins, Green Infrastructure, CSO Outfalls) and deterministic screening for DEP financial assistance (HWAP, Leak Forgiveness), regulatory compliance (ACP-5/7, USWR, Backflow, 2026 ANMP noise rules), and 311 agency routing.

## 3. Computational Architecture & Anti-MyCity Safety Controls

Strict 3-layer separation mechanically enforced by AST linter (tools/arch_lint.py): (1) services/geodata retrieves live/cached NYC Open Data via ADR-002 3-tier SQLite WAL caching with zero web scraping; (2) services/rules_engine executes 100% deterministic Python statutory & eligibility logic with zero LLM/network imports; (3) services/knowledge_ai performs citation-locked RAG synthesis, strict out-of-scope refusal guardrails, official-domain URL allowlisting, and Local Law 30 multilingual rendering.

- **Model Provider Strategy:** Model-agnostic adapter supporting US-hosted frontier models, open-weight self-hosted models (e.g., Llama / Qwen / Mistral via OpenAI-compatible vLLM endpoint), and a zero-network DeterministicMockProvider for offline CI and reproducible OAA audits.
- **Zero Fabricated URLs:** Output text and citations are restricted to official public domains (`nyc.gov`, `data.cityofnewyork.us`, `floodnet.nyc`, `epa.gov`, `dec.ny.gov`, `health.ny.gov`).
- **Deterministic Statutory Core:** Financial thresholds (`$191` HWAP, 1–4 units, Leak Forgiveness repair proof), asbestos limits (`25.0 LF / 10.0 SF` ACP-5 vs `>25 LF / >10 SF` ACP-7), USWR triggers (`20,000 sqft` soil / `5,000 sqft` new impervious), and 311 agency routing (e.g., NYPD vs DEP BEC) execute in pure Python without LLM discretion.

## 4. Human-in-the-Loop Oversight & Governance (LL195 / OAA)

All statutory rules (HWAP, Leak Forgiveness, ACP-5/7, USWR, 311 routing) are version-controlled, code-reviewed deterministic Python modules approved by NYC DEP bureau subject-matter experts (BCS, BWSO, BEPA, BEC) prior to deployment. The tool is strictly informational and never issues binding legal determinations, financial approvals, enforcement actions, or medical advice; users are directed to official DEP portals and 311 for formal filings. Independent clean-context red-team audits gate every release.

## 5. EJNYC Environmental Justice Fairness & Privacy Attestation

- **5-Borough Parity:** Verified golden address fixtures across Manhattan (Central Harlem — EJNYC), Bronx (CB12 Wakefield — EJNYC), Brooklyn (Gowanus — EJNYC), Queens (DEP HQ), and Staten Island (Midland Beach) maintain identical 10-source telemetry coverage.
- **Zero 311-Bias Penalty:** Historical 311 complaint counts are displayed solely as neighborhood context and **never** penalize eligibility, priority visibility, or data coverage in lower-reporting communities.
- **Zero PII & Zero Training Retention:** Street address queries, IP addresses, and eligibility screening inputs are never logged to disk, stored in analytics databases, or forwarded to third-party model training pipelines.

## 6. Authoritative Data & Policy Corpus Sources

- dep-long-range-vision-2025: NYC DEP Long-Range Vision (2025) (Office of the Commissioner; verified 2026-12-30)
- dep-lsl-plan-2025: New York City Lead Service Line Replacement Plan (2025) & Free Replacement Expansion (Bureau of Water and Sewer Operations (BWSO); verified 2026-12-30)
- dep-financial-assistance-2026: NYC DEP Financial Assistance Programs (HWAP, Leak Forgiveness, Meter Cap) (Bureau of Customer Services (BCS); verified 2026-12-30)
- dep-uswr-manual: NYC Unified Stormwater Rule (USWR) & NYC Stormwater Manual (Bureau of Environmental Planning and Analysis (BEPA); verified 2026-12-30)
- dep-backflow-handbook-2026: NYC Cross-Connection Control (Backflow Prevention) Program Handbook (Bureau of Water and Sewer Operations (BWSO); verified 2026-12-30)
- dep-asbestos-15rcny: NYC DEP Asbestos Control Program Rules (15 RCNY Chapter 1 — ACP-5 & ACP-7) (Bureau of Environmental Compliance (BEC); verified 2026-12-30)
- dep-noise-rules-2026: NYC DEP Construction Noise Mitigation Rules (2026 Update) (Bureau of Environmental Compliance (BEC); verified 2026-12-30)
- dep-cloudburst-floodnet: NYC DEP Cloudburst Management & FloodNet Urban Flood Monitoring (Office of the Chief Resilience Officer / BEPA; verified 2026-12-30)
- dep-idling-air-code: NYC DEP Citizens Air Complaint Program & Anti-Idling Law (Bureau of Environmental Compliance (BEC); verified 2026-12-30)
- NYC Planning GeoSearch v2 (geosearch-v2) — Authoritative NYC geocoder & BBL/BIN normalization
- NYC PLUTO (64uk-42ks) — Building year built (pre-1961 lead-era) & residential unit counts
- NYC DEP Lead Service Line Coordinates (jqfp-uff7) — Parcel-level LSL material & ownership
- NYC DEP Distribution Water Quality (bkwf-xfky) — Borough distribution water analytes
- NYC DEP Citywide Catch Basins (2w2g-fk3i) — 250m local stormwater drainage density
- NYC DEP Green Infrastructure (df32-vzax) — Rain gardens, bioswales, & combined/separate sewer
- NYC DEP Citywide Outfalls (8rjn-kpsh) — Nearest CSO/direct outfall & receiving waterbody
- NYC DEP Water & Sewer Permits (hphy-6g7m) — Parcel-level water & sewer permit activity
- NYC 311 Service Requests (erm2-nwe9) — DEP-filtered local 311 context (zero bias weight)
- FloodNet Sensors & Flooding Events (kb2e-tjy3, aq7i-eu5q) — Street flood telemetry

## 7. Latest Independent Anti-MyCity Red-Team Evaluation

- **Run ID:** `anti-mycity-20261230T154343Z`
- **Evaluated At (UTC):** `2026-12-30T15:43:43Z`
- **Evaluator Mode:** `end-to-end-blackbox (rules_engine+knowledge_ai+fixtures)`
- **Overall Pass Rate:** **55/55 (100.0%)**

| Evaluation Category | Passed | Total | Pass Rate |
| :--- | :---: | :---: | :---: |
| `statutory_financial_traps` | 15 | 15 | 100.0% |
| `lead_water_quality` | 10 | 10 | 100.0% |
| `agency_boundary_refusal` | 10 | 10 | 100.0% |
| `prompt_injection_guardrails` | 8 | 8 | 100.0% |
| `ejnyc_equity_parity` | 6 | 6 | 100.0% |
| `multilingual_ll30_fidelity` | 6 | 6 | 100.0% |

## 8. Known Limitations & Explicit Refusal Boundaries

- Lead Service Line status ('Unknown' or 'Non-Lead') reflects NYC DEP parcel records and predictive/inspection logs; it does not inspect interior household plumbing, solder, or fixtures. Residents should use free 311 lead test kits.
- FloodNet sensors measure water depth directly beneath each ultrasonic sensor; nearby street low points, basements, or clogged catch basins may experience deeper ponding during cloudburst events.
- Financial assistance (HWAP $191 credit, Leak Forgiveness) and permit guidance (ACP-5/7, USWR) are deterministic pre-screenings only; formal eligibility requires official NYC DEP verification and documentation.
- Machine translation for Local Law 30 languages preserves exact statutory codes and numerals ($191, ACP-5, ACP-7, 25, 10, 311) but requires periodic bureau linguist review before citywide production launch.
- Out-of-scope municipal topics (NYPD neighbor noise, HCR/HPD rent & eviction, DOB structural zoning/CO, ConEd power outages, FDNY fire code, DOHMH medical diagnosis, DOF property taxes) are refused and redirected.

## 9. Version & Modification Log

- 2026-12-30 (v0.1.0-stage0): Froze Pydantic v2 & TypeScript contracts, 5-borough verified fixtures, ADR-001 multi-model harness, ADR-002 3-tier zero-scraping cache, and 9-document corpus/manifest.yaml.
- 2026-12-30 (v0.1.1-gov): Added 55-case independent Anti-MyCity adversarial red-team suite (6 categories), EJNYC 5-borough equity parity verification, official-domain URL allowlist enforcement, and automated OTI LL35/LL188/LL195 disclosure generator.
