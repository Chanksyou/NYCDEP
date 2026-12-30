# MyBlock DEP — Civic UI Design System v2 (NYC DEP Palette + Water Flair)

*Grounded in: **NYC DEP Brand Blues**, **USWDS 3.0**, **ACCESS NYC Patterns** (`accesspatterns.cityofnewyork.us`), **NYC Planning ZoLa** split-screen cartography, **Local Law 30** multilingual/RTL support, and **2026 Public-Sector AI Citation Patterns**.*

---

## 1. Visual Direction: Calm, Visual-First "NYC Water" Aesthetic

* **Feel:** Refreshing, airy, effortless on the eyes—inspired by **NYC DEP's iconic municipal water blues**, luminous **Catskill Reservoir aqua**, and calm Scandinavian-civic minimalism.
* **Glance First, Expand for Details (Anti-Text-Wall Rule):**
  * **Zero multi-sentence paragraphs above the fold.** Every block dossier opens with visual gauges, crisp status badges, and 3 iconographic infrastructure counters (`FloodNet`, `Catch Basins`, `Rain Gardens`).
  * Full legal rules, BBL/BIN metadata, and source excerpts live inside smooth **`Show full details ▾`** accordions and clickable citation popovers so casual residents aren't overwhelmed while engineers/planners can inspect every citation in 1 click.
* **Water Flair (Tasteful, Never Gaudy):**
  * Subtle translucent **layered water-ripple SVG wave** accent in the address card header and Ask DEP panel header.
  * Gentle concentric **aqua ripple halo** around the selected address pin on the map.
  * Luminous **DEP Aqua radial arc gauge** for latest tap-water quality (`0.82 mg/L · Safe`) and emerald progress ring (`100%`) in the Local Law 35 Trust Drawer.
  * Crisp, soft-elevated white `16px` cards floating over a whisper-cool **Catskill Mist `#F2F8FB`** canvas.
* **Forbidden Clichés:** NO purple/violet accents, NO dark neon glow, NO dense text walls, NO redundant inset mini-maps when the full MapLibre canvas is visible, NO over-nested boxes.

---

## 2. NYC DEP Brand & Water-Flair Design Tokens

Define all tokens in `apps/web/src/styles/tokens.css` (all text pairs strictly meet **WCAG 2.1 AA >= 4.5:1** contrast):

```css
:root {
  /* Water-Mist Surfaces */
  --surface-canvas: #F2F8FB;           /* Soft Catskill mist background */
  --surface-canvas-alt: #EAF4F9;       /* Drawer / secondary tinted backdrop */
  --surface-card: #FFFFFF;             /* Pure white elevated card */
  --surface-glass: rgba(255, 255, 255, 0.88);
  --surface-pill: #EDF6FA;             /* Soft water-tinted chip well */
  --border-water: #D6E8F2;             /* Whisper-soft ice-blue hairline */
  --border-focus: #0072B5;             /* Crisp DEP blue focus ring */

  /* Official-Inspired NYC DEP Blues & Water Flair */
  --dep-deep: #0A3B5C;                 /* Deep Catskill reservoir blue (header start, headings) */
  --dep-blue: #0066A1;                 /* Iconic NYC DEP primary water blue */
  --dep-blue-bright: #0072B5;          /* Interactive buttons & active tabs */
  --water-aqua: #00A5CF;               /* Luminous aqua gauges, ripple rings, active accents */
  --water-aqua-soft: #E0F5FB;          /* Subtle aqua glow & citation chips */
  --water-canal: #7CC8E6;              /* Map waterways (Gowanus, East River, Hudson) */

  /* Semantic Environmental Accents */
  --gi-emerald: #1E824C;               /* Rain gardens, Likely Eligible, 100% eval ring */
  --gi-emerald-soft: #E8F7EE;
  --flood-amber: #C26A0A;              /* FloodNet beacons, Unknown LSL status */
  --flood-amber-soft: #FEF5E6;
  --alert-crimson: #B91C1C;            /* Confirmed Lead LSL, emergency water main break */
  --alert-crimson-soft: #FEECEC;

  /* Ink */
  --ink-primary: #0D2438;              /* Deep reservoir ink (>= 15:1 on white) */
  --ink-secondary: #48647A;            /* Calm slate-blue secondary (>= 6.1:1 on white) */
  --ink-inverse: #FFFFFF;

  /* Typography */
  --font-sans: "Public Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, monospace;

  /* Radii & Soft Water Elevation */
  --radius-sm: 8px;
  --radius-md: 12px;
  --radius-lg: 16px;
  --radius-pill: 9999px;
  --shadow-card: 0 2px 12px rgba(0, 90, 141, 0.06);
  --shadow-float: 0 8px 28px rgba(0, 90, 141, 0.12);
}
```

### Typography & Local Law 30 RTL Discipline
* **Headings & UI:** `Public Sans` (tight `-0.02em` tracking on address title `24–26px`; airy `1.5` line-height on concise summaries).
* **Numbers & IDs:** `IBM Plex Mono` (`tabular-nums`) for lab readings (`0.82 mg/L`), dollar credits (`$191`), counts (`50`), and `BBL` inside expandable metadata.
* **Multilingual & RTL:** All layout spacing uses **CSS Logical Properties** (`margin-inline-start`, `padding-inline`, `border-inline-start`) so switching to Arabic (`ar`) or Urdu (`ur`) flips `<html dir="rtl">` cleanly with zero broken alignment.

---

## 3. Layout Architecture (40/60 Airy Split-Screen + Mobile Storm Flow)

| Breakpoint | Layout Pattern | Core Goal |
| :--- | :--- | :--- |
| **Desktop (`>= 1024px`)** | **56px DEP-Blue Gradient Header + 40% Airy Left Panel / 60% Full-Bleed MapLibre Canvas** | Gives the interactive map maximum breathing room while keeping the left panel calm, scannable, and clutter-free. |
| **Tablet (`768px–1023px`)** | **50/50 Split or Collapsible Map Drawer** | Clean two-up metric tiles with generous margins. |
| **Mobile (`< 768px`)** | **Single-Column Visual Cards + Sticky Bottom `Overview / Map` Pill Switcher** | Fast thumb-friendly checking during NYC cloudbursts (`>= 44x44px` tap targets). |

---

## 4. Visual-First Component Inventory

### A. Top DEP Utility Bar (`56px`, subtle `#0A3B5C → #0066A1` gradient)
* Minimal aqua water-drop icon + **`MyBlock DEP`** (plus subtle tooltip/footer disclosure: *Independent Civic Prototype — Not an official NYC DEP website*).
* Rounded pill **GeoSearch Address Bar** (`450 Union St, Brooklyn`).
* Compact **5-Borough Quick Switcher Pills** (`Queens HQ`, `Bronx`, `Brooklyn`, `Manhattan`, `Staten Is.`) with crisp white active state.
* Compact **Language Dropdown (`EN ▾`)** supporting all 11 Local Law 30 codes.
* Luminous frosted-aqua **`Trust & Data`** pill button opening the Local Law 35 slide-over drawer.

### B. Left Airy Panel (Progressive Disclosure — 3 Minimal Tabs)
1. **Address Hero Card:**
   * Delicate translucent **water-wave SVG flourish** along the right edge.
   * Large street name (`450 Union St`), quiet neighborhood subtitle (`Gowanus · Brooklyn`), optional single soft pill (`EJNYC Area`), and collapsible BBL/Year-Built chip (`Details ▾`).
   * 3 crisp icon tabs: `Overview` · `Check Eligibility` · `Ask DEP`.
2. **`Overview` Tab (Scannable in 1 Second):**
   * **2-Up Visual Metric Row:**
     * **Tap Water Tile:** Minimalist **DEP Aqua Radial Arc Gauge** displaying latest free chlorine (`0.82 mg/L`) + tiny caption (`Tested Dec 14 · Safe`) — click to expand full `bkwf-xfky` lab readings.
     * **Lead Pipe Tile:** Clean shield icon + bold status (`Unknown` / `Non-Lead` / `Lead`) + 1 crisp pill button (`Free Test Kit →`).
   * **Neighborhood Water Assets Card:** 3 spacious horizontal icon-stat tiles (`3 FloodNet`, `50 Catch Basins`, `5 Rain Gardens`) — clicking any tile highlights/filters that layer on the MapLibre canvas!
   * **Bottom Floating `Ask DEP` Pill Input:** Subtle aqua focus border + 2 compact tap-to-ask suggestion chips (`Estimated bill?`, `Rain garden near me?`).
3. **`Check Eligibility` Tab (Deterministic Rule Screeners):**
   * Clean visual step toggles for **HWAP (`$191/yr`)**, **Leak Forgiveness**, **Asbestos (`ACP-5` vs. `ACP-7`)**, **USWR Stormwater**, and **Smart 311 Triage** — outputting big, scannable verdict cards stamped **`[RULE: ...]`** (zero LLM guessing).
4. **`Ask DEP` Tab (Citation-Locked, Low-Text Synthesis):**
   * Visual Verdict Card first when a deterministic rule applies (e.g., bold **`$191 / yr`** + emerald **`Likely Eligible`** pill + short checkmark chips).
   * Concise 2–3 line plain-English answer below + sleek clickable aqua source pills (`DEP Billing Guide ↗`, `2026 AMR Info ↗`) + collapsible **`Show full details ▾`** accordion.
   * Calm **Agency Boundary Refusal Banner** when a question is outside NYC DEP, handing off cleanly to **NYC 311**.

### C. Right Interactive Cartography Panel (`MapLibre GL`)
* Serene, light minimalist basemap with waterways tinted **DEP Aqua (`#7CC8E6`)**.
* Concentric **aqua water-ripple ring** pulsing gently (respecting `prefers-reduced-motion`) around the selected address pin.
* Crisp semantic pins: emerald leaf-drop (Rain Gardens), aqua droplet dots (Catch Basins), amber beacons (FloodNet sensors).
* Translucent frosted-glass floating mode switcher at bottom-right (`Water Quality | Drainage | Green Infrastructure | Satellite`).

### D. Slide-Over `AI Trust & Live Data — Local Law 35` Drawer
* Prominent **Emerald Circular Progress Ring (`100%`)** + `50 / 50 Safety Checks Passed`.
* 4 clean pill rows with icons & status dots proving **ADR-002 Zero-Scraping Efficiency** (`GeoSearch · 30d cache`, `Lead Pipes · 30d cache`, `Water Lab · 24h sync`, `NYC 311 · 30m sync`).
* 3 compact governance pills (`Zero PII`, `US Hosted`, `Open-Weight Ready`) + outline pill button **`Download LL35 JSON`**.

---

## 5. Stage 2 Evaluator Visual & Functional QA Rubric (>= 4/5 Required)
1. **Visual Calm & DEP Water Identity:** Authentic DEP blue/aqua palette, gentle water-wave & ripple flair, generous whitespace, zero walls of text above the fold.
2. **Functional Depth (Zero Stubs):** All 5 borough pills, GeoSearch, map layer filters, radial gauge expansion, Rule Screeners, Ask DEP citation popovers, Refusal Banner, RTL language flip, and LL35 JSON download work live in Playwright.
3. **Accessibility (WCAG 2.1 AA):** >= 4.5:1 contrast across all DEP blue/aqua text pairs, keyboard focus rings, `prefers-reduced-motion` compliance, zero overflow at `375px` mobile width.
4. **Provenance & Citation Fidelity:** Clear visual separation between `OPEN DATA`, `[RULE]`, and cited guidance; zero hallucinated URLs.
