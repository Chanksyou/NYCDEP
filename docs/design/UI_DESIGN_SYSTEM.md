# MyBlock DEP — Civic UI Design System & Component Specification

*Grounded in: **USWDS 3.0**, **ACCESS NYC Patterns** (`accesspatterns.cityofnewyork.us`), **NYC Planning Labs (ZoLa)** cartographic UX, **NYC Local Law 30** multilingual/RTL standards, and **2026 Public-Sector AI Citation & Transparency Patterns**.*

---

## 1. Visual Identity & Core Aesthetic Direction

* **Character:** Authoritative, calm, editorial NYC municipal utility—closer to **NYC Planning ZoLa + NYT Cartography + GOV.UK** than a generic SaaS dashboard.
* **Non-Negotiable Anti-"AI Slop" Guardrails:**
  * NO purple/violet accents, dark-mode neon glows, or CSS gradient text fills.
  * NO pulsing biscuit pills above headlines, grid/particle backgrounds, or icon-stuffed bento cards.
  * NO redundant mini-maps inside the left rail when the live interactive MapLibre canvas is visible.
  * NO over-nested rounded boxes (max 1 card surface depth; separate inner blocks with crisp `1px` hairlines and spacing).

---

## 2. Design Tokens (CSS Custom Properties)

Define all tokens in `apps/web/src/styles/tokens.css` (WCAG 2.1 AA minimum **4.5:1** body contrast, **3:1** UI controls):

```css
:root {
  /* Surfaces */
  --surface-canvas: #F6F7F9;       /* Warm civic paper background */
  --surface-card: #FFFFFF;         /* Primary elevated card */
  --surface-subtle: #EEF2F6;       /* Secondary data wells & user bubbles */
  --border-hairline: #D5DEE7;      /* Crisp 1px structural divider */
  --border-strong: #94A3B8;        /* Input borders & focus framing */

  /* Brand & Semantic Palette (NYC Water & Infrastructure) */
  --brand-navy: #0B2545;           /* Header bar, primary headings, RULE badges */
  --brand-navy-hover: #133863;
  --water-teal: #0D6E82;           /* Catch basins, OPEN DATA badges, links (contrast >= 5.5:1) */
  --water-teal-soft: #E6F4F7;
  --gi-emerald: #166534;           /* Rain gardens, porous pavement, passing evals */
  --gi-emerald-soft: #EAF7EE;
  --flood-amber: #B45309;          /* FloodNet sensors, Unknown LSL, EJNYC highlight */
  --flood-amber-soft: #FEF4E2;
  --alert-crimson: #B91C1C;        /* Confirmed Lead LSL, emergency 311 water main break */
  --alert-crimson-soft: #FEECEC;

  /* Ink */
  --ink-primary: #0F172A;          /* >= 16:1 on white */
  --ink-secondary: #475569;        /* >= 6.8:1 on white */
  --ink-inverse: #FFFFFF;

  /* Typography */
  --font-sans: "Public Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, monospace;

  /* Radii & Elevation */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-pill: 9999px;
  --shadow-card: 0 1px 2px rgba(11, 37, 69, 0.06);
  --shadow-float: 0 8px 24px rgba(11, 37, 69, 0.12);
}
```

### Typography Rules
* **Primary Typeface:** `Public Sans` (USWDS civic typeface) with tight heading tracking (`-0.02em` on `h1` 24–28px, `-0.01em` on `h2` 16–18px).
* **Data & Identifiers:** `IBM Plex Mono` with `font-variant-numeric: tabular-nums` for BBL (`4019180001`), lab metrics (`0.820 mg/L`, `1.01 NTU`), distances (`210.4 m`), and citation tags (`[RULE:hwap-2026]`).
* **Local Law 30 Multilingual & RTL Support:**
  * Use **CSS Logical Properties** (`margin-inline-start`, `padding-inline`, `border-inline-start`, `inset-inline-end`) across all components.
  * Automatically toggle `<html dir="rtl" lang="ar|ur">` when Arabic (`ar`) or Urdu (`ur`) is selected, and load appropriate Noto fallback stacks for `zh-Hans`, `bn`, `ko`, `ar`, `ur`, `ru`.

---

## 3. Layout Architecture & Responsive Behavior

| Breakpoint | Layout Pattern | Rationale |
| :--- | :--- | :--- |
| **Desktop (`>= 1024px`)** | **56px Sticky Top Bar + 44% Left Scrollable Dossier Rail / 56% Full-Bleed MapLibre Canvas** | Mirrors NYC Planning ZoLa; residents inspect building facts and spatial context simultaneously without tab-thrashing. |
| **Tablet (`768px–1023px`)** | **Sticky Top Bar + 50/50 Split OR Collapsible Map Sheet** | Preserves map readability while keeping text comfortably wide (`>= 52ch`). |
| **Mobile (`< 768px`)** | **Single-Column Resident Flow + Sticky Bottom `Map / Dossier` Segmented Toggle** | New Yorkers check flood alerts, 311 routing, and water notices on phones during storms; tap targets `>= 44x44px`. |

---

## 4. Core Component Inventory & Required States

### A. Top Civic Utility Bar (`56px`, `#0B2545`)
1. **Brand Mark:** Minimal geometric water-drop icon + `MyBlock DEP` + subtle subtitle `Independent NYC DEP Civic Prototype` (clear public disclaimer—never impersonates an official agency seal).
2. **GeoSearch Address Bar:** Live autocomplete (`debounce 250ms`) with keyboard arrow navigation + clear button.
3. **5-Borough Instant Switcher Chips:** One-click showcase addresses so DEP officials & reviewers test all 5 boroughs immediately (`DEP HQ · Queens`, `Bronx CB12`, `Gowanus · BK`, `Harlem · MN`, `Midland Beach · SI`).
4. **Local Law 30 Language Selector:** Dropdown supporting all 11 `LanguageCode` values.
5. **`LL35 Trust & Data` Trigger Button:** Opens the slide-over Public AI Governance Drawer.

### B. Left Editorial Workspace (3 Focused Tabs)
1. **Tab 1 — `Block Dossier` (100% Deterministic Open Data):**
   * **Address Header:** Street label, Borough, monospace `BBL` & `BIN`, Year Built (highlighting pre-1961 lead era when applicable), and `EJNYC Priority Area` badge when true.
   * **Card 1 — Tap Water & Lead Service Line:**
     * Color-coded semantic status badge (`Not Lead` emerald, `Unknown` amber, `Potential Lead / Galvanized` amber, `Lead` crimson).
     * Explicit ownership & action strip (*"NYC mains are lead-free; building service lines are private. Any resident can request a free 311 lead test kit."* + 1-click official `nyc.gov/dep/lead` link).
     * Compact tabular table of latest real `bkwf-xfky` lab readings (`Chlorine`, `Turbidity`, `Temperature`, `Conductance`) with station ID, sample date, and `OPEN DATA · bkwf-xfky` badge.
   * **Card 2 — Street Flood & Stormwater Infrastructure:**
     * Key count rows: Nearby **FloodNet Sensors** (with explicit elevation-offset disclaimer), **Catch Basins within 250m**, **Green Infrastructure / Rain Gardens within 500m**, **Nearest Outfall** (CSO/MS4 + receiving waterbody), and **90-Day DEP 311 Activity**.
   * **Card 3 — Water & Sewer Permits (`hphy-6g7m`):** Recent permit filings on the block/lot with status badges and clean empty state if none exist.
2. **Tab 2 — `Rule Screeners` (100% Deterministic Policy Calculators):**
   * Clearly labeled header badge: **`DETERMINISTIC RULE ENGINE · ZERO AI GUESSING`**.
   * Interactive tabbed/accordion screeners backed directly by `services/rules_engine/`:
     * **Water Bill Relief:** HWAP (`1–4 family` + `HEAP/SCHE/DHE/Veteran`) & Leak Forgiveness + 2026 AMR Estimated Bill guidance.
     * **Renovation & Compliance:** Asbestos **`ACP-5` vs. `ACP-7`** (`25 LF / 10 SF` live threshold feedback) & **Unified Stormwater Rule (USWR)** (`20,000 sqft` soil / `5,000 sqft` impervious).
     * **Smart 311 Triage:** Instant agency routing separating DEP (BWSO/BEC/Citizens Air Idling) from NYPD (residential noise) or HPD.
3. **Tab 3 — `Ask DEP (Cited)` (Citation-Locked Multilingual AI):**
   * Suggested resident question chips tailored to the *currently selected address* (e.g., *"My water bill jumped and says Estimated—do I qualify for HWAP?"*, *"What does Unknown lead status mean?"*, *"Can I disturb 30 linear feet of asbestos on an ACP-5?"*).
   * **Visually Separated Response Anatomy:**
     1. If a rule fired: Navy-framed **`DETERMINISTIC RULE ENGINE`** verdict card at top (`[RULE:...]`).
     2. Below it: **`CITED DEP GUIDANCE`** plain-language explanation with inline clickable `[DOC:...]` / `[RULE:...]` / `[DATA:...]` chips.
     3. Clicking any chip opens a compact **Citation Inspector Popover** showing official title, section, last-verified date, excerpt, and direct `nyc.gov/dep` link.
     4. **Agency Boundary Refusal Banner:** When `refusal_triggered=true`, renders a calm bordered notice explaining why MyBlock DEP will not guess outside DEP jurisdiction, with a direct **NYC 311** link.

### C. Right Interactive Cartography Panel (`MapLibre GL`)
* Bright, uncluttered Positron-style light vector basemap (free tiles, zero Mapbox token lock-in).
* **Crisp Semantic Layers with Interactive Legend Toggles:**
  * Selected Address Pin (`#0B2545` harbor-navy drop marker + highlighted lot ring)
  * Rain Gardens & Green Infrastructure (`#166534` emerald markers with click popups)
  * Catch Basins (`#0D6E82` subtle teal dots)
  * FloodNet Sensors (`#B45309` amber markers with elevation-offset tooltip)
* Floating bottom-right frosted legend + scale bar + keyboard-accessible zoom/reset controls.

### D. Slide-Over `Local Law 35 / LL 188 Public AI Trust Drawer`
* **Verification Banner:** Live pass rate from `governance/eval_summary.json` (e.g., `Anti-MyCity Adversarial Eval Suite: 50/50 Passed (100%)`).
* **Data Freshness & Zero-Scraping Table:** Lists every active `AddressDossier.sources` entry with status dot (`Cached 30d` / `Synced 24h` / `Synced 30m` / `Degraded` / `Fixture`), record count, and fetched timestamp.
* **Governance Checklist:** `Zero PII Stored`, `US Data Residency`, `Open-Weight LLM Compatible`, `Material Public Impact Disclosed (LL35/LL188)`.
* **One-Click Export:** `Download OTI LL35 Disclosure JSON` button serving `/api/v1/trust/ll35`.

### E. Degraded & Empty States (Mandatory Resilience UX)
* **Partial Upstream Failure:** If one Socrata source returns `status="degraded"`, show an inline amber notice on *that card only* (*"Showing cached data · Live NYC Open Data feed temporarily slow"*). Never crash or blank the page.
* **Skeleton Loaders:** Height-matched subtle shimmer skeletons preventing layout shift (CLS < 0.05) during cold lookups.

---

## 5. Stage 2 Evaluator Visual & Functional QA Rubric

When the clean-context Evaluator audits `apps/web/` with Playwright, every criterion must score **>= 4/5**:
1. **Design Quality & Visual Hierarchy:** Calm civic editorial tone, unmistakable separation of Live Data vs. Deterministic Rules vs. Cited AI, zero forbidden AI-slop tropes.
2. **Functional Completeness (Zero Stubs):** All 5 borough chips, GeoSearch input, MapLibre layer toggles, Rule Screeners, AskDEP citation popovers, Refusal Banner, Language Switcher (including RTL flip for Arabic/Urdu), and LL35 Trust Drawer work end-to-end with zero console/network errors.
3. **Accessibility (WCAG 2.1 AA):** Keyboard tab flow, ARIA labels on map/tabs/drawer, >= 4.5:1 contrast, clean mobile 375px layout with zero horizontal overflow.
4. **Trust & Citation Fidelity:** Every `[DOC]` / `[RULE]` / `[DATA]` chip resolves to real metadata and a valid `nyc.gov` URL; zero unverified claims.
