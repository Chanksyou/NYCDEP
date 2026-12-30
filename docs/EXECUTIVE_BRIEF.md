# Executive Brief: MyBlock DEP — Address-Aware, Citation-Locked Civic Intelligence

**TO:** Commissioner Lisa F. Garcia; Chief Resilience Officer Sanjay Seth; Leadership of BWSO, BCS, BEPA, and BIT (NYC Department of Environmental Protection)
**DATE:** December 30, 2026
**SUBJECT:** Eliminating Resident Portal Fragmentation & Hallucination Risk Through Deterministic Rules, Zero-Scraping Telemetry, and a 90-Day Environmental Tech Lab–Style Pilot

---

## 1. Executive Summary & The Public Problem

New York City residents, homeowners, tenants, and contractors currently navigate a fragmented patchwork of NYC DEP PDFs, Socrata Open Data maps, 311 intake queues, and bureau web pages to answer urgent block-level questions. Five converging 2026–2027 operational pressures make a unified, trustworthy public interface mission-critical:

1. **2026 AMR Estimated-Bill Spike & Assistance Confusion (BCS):** Automated Meter Reading (AMR) battery transitions have driven surges in estimated billing inquiries. Eligible 1–4 family homeowners receiving HEAP, SCHE, DHE, or Veterans exemptions frequently miss the **$191 Home Water Assistance Program (HWAP)** credit, while residents with sudden pipe leaks submit incomplete **Leak Forgiveness** requests without mandatory licensed-plumber repair documentation.
2. **124,000+ Lead & 125,000+ Unknown Service Lines Ahead of 2027 Federal Deadlines (BWSO):** Ahead of the **November 1, 2027 EPA LCRI** tightening (lead action level dropping from 15 to 10 µg/L) and **April 2027 EPA PFAS** monitoring/MCL milestones, New Yorkers remain confused about private service-line ownership, pre-1961 pipe risk, universal **free 311 lead test kits** (for both renters and owners), and targeted free replacement zones (**Bronx CB12**, plus 2026 expansions to **Flushing** and **Borough Park** requiring DEP outreach postcards).
3. **Cloudburst & Street-Flooding Preparedness (Office of the CRO / BEPA):** Residents lack a single parcel view combining **FloodNet** ultrasonic sensors (`kb2e-tjy3`/`aq7i-eu5q`), nearby catch basins (`2w2g-fk3i`), green infrastructure bioswales (`df32-vzax`), and receiving CSO outfalls (`8rjn-kpsh`)—along with plain-language sensor elevation disclaimers.
4. **High-Stakes Contractor & 311 Misrouting Friction (BEC / BEPA):** Misinterpreting **15 RCNY ACP-5 vs. ACP-7** boundaries (`25.0 LF / 10.0 SF` vs. `>25 LF / >10 SF` + 7-day ARTS notice), **USWR** stormwater thresholds (`20,000 sqft` soil / `5,000 sqft` new impervious), annual certified **RPZ/DCV backflow** testing, **June 2026 ANMP** after-hours noise rules, or routing 2 AM neighbor music to DEP instead of **NYPD via 311** wastes field inspection capacity.
5. **EJNYC "All In" Environmental Justice Equity:** Priority EJNYC communities (South Bronx, Central Harlem, Gowanus, Southeast Queens) require full 5-borough telemetry parity and **Local Law 30** multilingual access across 10 designated languages (including RTL Arabic and Urdu)—without 311 complaint-volume bias penalizing lower-reporting blocks.

**MyBlock DEP** resolves all five challenges in one accessible, address-aware civic web platform engineered from day one for NYC public-sector AI scrutiny.

---

## 2. The "Anti-MyCity" Safety & OTI Governance Architecture

Public trust in municipal AI cannot tolerate the failure modes seen in unconstrained civic chatbots (fabricated `nyc.gov` URLs, illegal policy hallucinations, or out-of-scope legal/medical advice). MyBlock DEP implements an **AST-enforced, three-layer separation of Facts, Law, and Language**:

| Architectural Layer | Module Ownership | Safety & Governance Guarantee |
| :--- | :--- | :--- |
| **Layer 1: Facts** | `services/geodata/` | Authoritative NYC GeoSearch v2 + 10 verified NYC Open Data / FloodNet layers with per-source freshness timestamps and graceful degradation. |
| **Layer 2: Deterministic Law** | `services/rules_engine/` | **100% pure Python statutory & eligibility calculators** (HWAP, Leak Forgiveness, ACP-5/7, USWR, Backflow, 311 routing). **Zero LLM or network imports allowed** (mechanically enforced by `tools/arch_lint.py`). |
| **Layer 3: Grounded Language** | `services/knowledge_ai/` | Citation-locked RAG bound strictly to `corpus/manifest.yaml` (`[DOC]`, `[RULE]`, `[DATA]`), official-domain URL allowlist (`nyc.gov`, `data.cityofnewyork.us`, `floodnet.nyc`, `epa.gov`, `dec.ny.gov`, `health.ny.gov`), out-of-scope refusal guardrails (HCR/HPD rent, DOB zoning, NYPD noise, ConEd outages, DOHMH medical diagnosis), and Local Law 30 multilingual rendering preserving exact statutory codes (`$191`, `ACP-5`, `ACP-7`, `25`, `10`, `311`). |

- **55-Case Independent Anti-MyCity Red-Team Suite (`evals/`):** Automated black-box verification across 6 risk categories—Statutory/Financial Traps (15), Lead & Water Quality Accuracy (10), Agency Boundary Refusals (10), Prompt Injection & Jailbreak Resistance (8), EJNYC 5-Borough Parity (6), and Local Law 30 Multilingual Fidelity (6).
- **Turnkey OTI Local Law 35 (2022) & LL 188 / LL 195 (2025) Readiness (`governance/`):** Reproducible scripts auto-generate machine-readable `governance/ll35_disclosure.json` and public `governance/LL35_DISCLOSURE.md` attesting to material public impact, open-weight model compatibility, **zero PII stored**, **US data residency**, human-in-the-loop SME oversight, and live red-team benchmark scores.

---

## 3. BIT & Ratepayer Efficiency: ADR-002 Zero-Scraping, 3-Tier Caching

To protect NYC Open Data infrastructure, eliminate fragile HTML scraping, and keep municipal cloud costs minimal for ratepayers, MyBlock DEP follows **ADR-002**:

- **Tier 1 — Curated Policy Corpus (Zero Runtime Scraping):** Official DEP handbooks (`corpus/manifest.yaml`) are stored as version-dated Markdown indexed in local SQLite FTS5 at deploy time. A lightweight weekly `HTTP HEAD` (`ETag`/`Last-Modified`) check alerts curators only when an upstream `nyc.gov/dep` file changes.
- **Tier 2A — Compact Reference Layers (Metadata-Gated Delta Sync):** Outfalls (`8rjn-kpsh`), FloodNet sensors (`kb2e-tjy3`), Green Infrastructure (`df32-vzax`), and recent borough Water Quality (`bkwf-xfky`) check Socrata's ~2 KB `rowsUpdatedAt` metadata before syncing into SQLite WAL mode (<2 ms local reads).
- **Tier 2B — Parcel & Time-Series Feeds (Targeted `$select` + SWR + Watermarks):** Large tables (`jqfp-uff7` 800k LSL rows, `64uk-42ks` 850k PLUTO rows, `2w2g-fk3i` 150k catch basins, `erm2-nwe9` 311) fetch only required columns via `$select` with Stale-While-Revalidate TTLs (**30 days** parcel/LSL/PLUTO, **24 hours** permits/water quality, **30 minutes** 311/FloodNet) and high-water-mark filters (`sampledatetime > :last_ts`).
- **Operational Impact:** **95%+ reduction in upstream API calls**, **<50 ms warm dossier latency**, full resilience against Socrata throttling/outages, and a clean `CacheStore` swap to DEP-managed PostgreSQL/PostGIS in production.

---

## 4. 90-Day Pilot Proposal (Environmental Tech Lab PoC Structure)

Modeled on NYC DEP's proven **Environmental Tech Lab** 3-month proof-of-concept cadence, MyBlock DEP can transition from validated prototype to production-ready pilot in 90 days with zero resident PII exposure:

| Phase | Timeline | Bureau Leads | Key Deliverables & Validation Gates |
| :--- | :--- | :--- | :--- |
| **Phase 1: Security, Telemetry & SME Calibration** | Days 1–30 | **BIT**, BCS, BWSO, BEPA, BEC | BIT architecture & OAA LL195 review; verify live Socrata App Token & SQLite/PostGIS cache under ADR-002; Bureau SME sign-off on deterministic HWAP, Leak Forgiveness, LSL zone, ACP-5/7, USWR, and June 2026 ANMP rule tables. |
| **Phase 2: Controlled EJNYC & Multilingual Shadow Pilot** | Days 31–60 | **CRO**, BCS, BWSO, Community Affairs | Shadow-test across 5-borough addresses anchored in **Bronx CB12**, **Gowanus**, **Central Harlem**, **Flushing**, and **Borough Park**; DEP bilingual staff review Local Law 30 outputs (`es`, `zh-Hans`, `bn`, `ru`, `ar`, `ur`); calibrate 311 routing deflection with Call Center QA. |
| **Phase 3: Independent Red-Team & OTI Filing Package** | Days 61–90 | **BIT / OAA**, Commissioner's Office | Independent clean-context red-team evaluation (>=55 cases); finalize OTI **Local Law 35 / LL 188** disclosure package (`governance/LL35_DISCLOSURE.*`); Go/No-Go briefing for public beta launch on `nyc.gov/dep`. |

### Target Pilot Operational KPIs

| Metric | Target Threshold | Measurement Mechanism |
| :--- | :--- | :--- |
| **Deterministic Rule Accuracy** (HWAP, Leak, ACP-5/7, USWR, 311) | **100%** | Automated `make check-rules` & 55-case black-box eval gate |
| **Fabricated / Off-Domain URL Rate** | **0.0%** | Strict domain allowlist verified on every response & CI build |
| **Anti-MyCity Adversarial & Prompt-Injection Pass Rate** | **>= 98%** (100% on legal/medical refusals) | Independent `evals/runner.py` -> `governance/eval_summary.json` |
| **Warm Parcel Dossier Latency (P95)** | **< 50 ms** | ADR-002 Tier 2A/2B persistent cache telemetry |
| **311 Non-DEP Misrouting Deflection** (NYPD noise, HPD, ConEd) | **>= 25% reduction** in misrouted pilot inquiries | Pilot click-through & 311 referral instrumentation (zero PII) |
| **EJNYC Engagement Parity** (Free 311 Lead Kit & HWAP Click-Through) | **Parity or uplift** in EJNYC tracts vs. citywide baseline | Aggregate borough/tract-level anonymous funnel metrics |
