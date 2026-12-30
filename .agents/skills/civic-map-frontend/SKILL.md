---
name: civic-map-frontend
description: Civic UI/UX, MapLibre GL geospatial visualization, WCAG 2.1 AA accessibility, Local Law 30 RTL support, and anti-AI-slop design standards for apps/web/. Load when building or evaluating the public-facing frontend.
---

# Civic Map & Public DEP Frontend Playbook (v2 — DEP Water Flair)

> **Canonical Design Spec:** Always read `docs/design/UI_DESIGN_SYSTEM.md` before writing any UI component or CSS.

## Core Product Aesthetic (Airy NYC DEP Water Identity)
- **Palette:** Official-inspired **NYC DEP Water Blue (`#0066A1`)**, **Deep Reservoir Blue (`#0A3B5C`)**, **Luminous Aqua (`#00A5CF`)**, soft **Catskill Mist canvas (`#F2F8FB`)**, **Watershed Emerald (`#1E824C`)**, and warm **Flood Amber (`#C26A0A`)**—all WCAG 2.1 AA verified (`>= 4.5:1`).
- **Visual-First, Zero Text Walls:** Keep the primary view calm, breathable, and glanceable in 1 second (aqua radial Tap Water gauge, bold Lead Pipe shield tile, 3-chip Neighborhood Water Assets row, subtle translucent water-wave header flourish). Hide dense legal prose and BBL/source metadata behind `Show full details ▾` accordions and citation popovers.
- **Forbidden Tropes:** NO purple/violet, NO dark neon glow, NO dense text paragraphs above the fold, NO redundant inset mini-maps when the live MapLibre canvas is visible, NO over-nested cards.
- **Typography & RTL:** `Public Sans` + `IBM Plex Mono` (`tabular-nums`). Use **CSS Logical Properties** (`margin-inline-start`, `padding-inline`, `border-inline-start`) so Local Law 30 Arabic (`ar`) and Urdu (`ur`) flip cleanly with `<html dir="rtl">`. Respect `prefers-reduced-motion` on subtle water-ripple halos.

## Required Core Surfaces & Provenance Separation
1. **Top DEP Utility Bar (56px):** DEP-blue gradient bar with water-drop mark + independent-prototype disclosure, pill GeoSearch autocomplete, 5-Borough quick pills, compact `EN ▾` language switcher, and frosted-aqua `Trust & Data` drawer trigger.
2. **40/60 Split Desktop Workspace (Mobile: Sticky Overview/Map Switcher):**
   - **`Overview` Tab:** Water-wave Address Hero + 2-up visual tiles (Aqua Radial Tap Water Gauge + Lead Pipe Shield) + 3-chip Neighborhood Water Assets row (`FloodNet`, `Catch Basins`, `Rain Gardens` linked to map filters) + bottom aqua-accented `Ask DEP` input bar.
   - **`Check Eligibility` Tab:** Interactive deterministic calculators (HWAP `$191/yr`, Leak Forgiveness, ACP-5/7, USWR, 311 Triage) stamped `[RULE: ...]`.
   - **`Ask DEP` Tab:** Big visual Rule Verdict card + concise 2–3 line cited guidance with clickable aqua source pills + collapsible `Show full details ▾` + structured **Agency Boundary Refusal Banner** handing off to NYC 311.
3. **Interactive MapLibre GL Canvas (60% width):** Serene light basemap with DEP Aqua waterways (`#7CC8E6`), concentric aqua ripple pin, semantic markers, and frosted-glass bottom-right layer switcher.
4. **Slide-Over `AI Trust & Live Data` Drawer:** Emerald `100%` progress ring (`50/50 Safety Checks Passed`), 4 clean cache-freshness pills (`30d cache`, `24h sync`, `30m sync`), governance badges (`Zero PII`, `US Hosted`, `Open-Weight Ready`), and `Download LL35 JSON`.

## Contract Discipline
- Import ALL API types exclusively from `packages/contracts/ts/schema.ts` (never hand-edit or duplicate interfaces).
- Support `NEXT_PUBLIC_USE_FIXTURES=true` for instant offline/CI rendering against `fixtures/addresses/`.
