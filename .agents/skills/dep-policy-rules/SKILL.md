---
name: dep-policy-rules
description: Verified 2026 NYC DEP statutory, financial assistance, lead replacement, asbestos, stormwater, and 311 routing rules for services/rules_engine/. Load when implementing or testing deterministic policy logic.
---

# NYC DEP Deterministic Policy Rules Playbook (2026 Verified)

> **Hard Invariant:** Every eligibility check, dollar figure, square-footage/linear-footage trigger, and 311 routing decision MUST be implemented as **pure, deterministic Python functions** in `services/rules_engine/`. Zero LLM calls permitted.

## 1. Financial Assistance Programs (Bureau of Customer Services)
- **Home Water Assistance Program (HWAP):**
  - Property must be a **1-to-4 family home** (residential).
  - Owner must have at least one qualifying benefit: **HEAP Regular Heating Benefit**, **SCHE** (Senior Citizens Homeowners Exemption), **DHE** (Disabled Homeowners Exemption), or **Veteran's Exemption** (NYC DOF).
  - Benefit: Automatic annual credit (**$191** as of late 2026; always cite effective year & `nyc.gov/site/dep/pay-my-bills/financial-assistance-programs.page`).
- **Leak Forgiveness Program:**
  - Eligible if customer experienced a sudden, hidden/unexpected plumbing leak causing a spike above normal consumption AND has repaired the leak (documentation/plumber proof required).
- **AMR Estimated Billing Context (2026):**
  - DEP is replacing 600,000+ aging AMR meter transmitters (causing elevated estimated bills in FY 2026). If a user reports an "Estimated" bill jump, direct them to check meter transmitter status on MyDEP and schedule a free DEP meter reading / transmitter swap.

## 2. Lead Service Line (LSL) Guidance & Replacement Eligibility
- **Ownership Rule:** NYC water mains are lead-free; **private property owners** own the service line connecting building to main. NYC banned new LSLs in **1961**.
- **Free Lead Test Kit:** Available to **any NYC resident** (renter or owner) at no cost via **311** or `nyc.gov/dep/lead` (results mailed within ~30 days).
- **Free LSL Replacement Program (2026):**
  - Expanding neighborhood-by-neighborhood using federal BIL/state grants (active/expanding in parts of **Bronx / CB12**, **Flushing, Queens**, and **Borough Park, Brooklyn**), OR automatically when **DDC/DEP** street water main/sewer work impacts a lead line.
  - **CRITICAL TRAP (Anti-MyCity Check):** Outside DDC dig impacts, free replacement currently requires receiving an official DEP postcard/flyer in an eligible zone. NEVER tell a luxury condo or non-zone owner that DEP automatically pays for private replacement citywide!
- **Upcoming Federal Rule:** EPA LCRI lowers lead action level from **15 µg/L → 10 µg/L** on **November 1, 2027** and mandates full LSL elimination by **2037**.

## 3. Compliance Thresholds (BEC / BEPA / BWSO)
- **Asbestos (`15 RCNY § 1-22` — ACP-5 vs. ACP-7):**
  - Always requires a **DEP-certified asbestos investigator** survey (owner's responsibility, not contractor's).
  - **ACP-5:** No ACM present, OR ACM present but undisturbed, OR minor project disturbing **<= 25 linear feet AND <= 10 square feet** of ACM, OR exempt activity (`15 RCNY § 1-23`).
  - **ACP-7:** Any work disturbing **> 25 linear feet OR > 10 square feet** of ACM — must be filed in ARTS at least **7 days** ahead with fee.
- **Unified Stormwater Rule (USWR):**
  - Triggers on soil disturbance **>= 20,000 sq ft** OR creation of **>= 5,000 sq ft** of new impervious surface (requires Stormwater Construction Permit & SWPPP).
- **Construction Noise Mitigation (Updated June 2026):**
  - Standard Noise Mitigation Plan (NMP) required on site; after-hours construction requires an **Alternative Noise Mitigation Plan (ANMP)** / variance.
- **Backflow Prevention (Jan 2026 Cross-Connection Control Handbook):**
  - Required for hazardous/commercial/multi-family facilities based on hazard classification (RPZ vs. DCV); annual testing required by a NYS-certified backflow tester.

## 4. Smart 311 / Enforcement Triage
- Clogged catch basin / street flooding / sewer backup / water main break / hydrant leak → **311 (DEP BWSO)** (emergency water main breaks: immediate 311 dispatch).
- Commercial truck/bus idling (> 3 min, or > 1 min adjacent to school) → **DEP Citizens Air Complaint Program**.
- Construction/commercial noise → **311 (DEP BEC Noise)** (residential neighbor noise → NYPD, NOT DEP!).
