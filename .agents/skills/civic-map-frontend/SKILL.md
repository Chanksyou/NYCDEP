---
name: civic-map-frontend
description: Civic UI/UX, MapLibre GL geospatial visualization, WCAG 2.1 AA accessibility, Local Law 30 RTL support, and anti-AI-slop design standards for apps/web/. Load when building or evaluating the public-facing frontend.
---

# Civic Map & Public DEP Frontend Playbook

> **Canonical Design Spec:** Always read `docs/design/UI_DESIGN_SYSTEM.md` before writing any UI component or CSS.

## Core Product Aesthetic (Anti-"AI Slop" Civic Standard)
- **Visual Identity:** Authoritative NYC municipal utility inspired by **NYC Planning ZoLa + USWDS + ACCESS NYC Patterns** (paper canvas `#F6F7F9`, harbor navy `#0B2545`, reservoir teal `#0D6E82`, rain-garden emerald `#166534`, flood amber `#B45309`, lead crimson `#B91C1C`).
- **Forbidden Tropes:** NO purple/violet on dark, NO pulsing biscuit pills above headlines, NO gradient text fills, NO icon-stuffed bento grids, NO redundant mini-maps inside the left rail when the main map is visible, NO over-nested cards.
- **Typography & RTL:** `Public Sans` + `IBM Plex Mono` (`tabular-nums` for BBLs & lab metrics). Use **CSS Logical Properties** (`margin-inline-start`, `padding-inline`, `border-inline-start`) so Local Law 30 Arabic (`ar`) and Urdu (`ur`) flip cleanly with `<html dir="rtl">`.
- **Styling:** Clean design-token CSS variables (`src/styles/tokens.css`) paired with modular CSS/Tailwind (strictly mapped to tokens—no ad-hoc arbitrary hex codes).

## Required Core Surfaces & Provenance Separation
1. **Top Civic Utility Bar (56px):** Unofficial-prototype disclaimer, GeoSearch autocomplete, 5-Borough instant demo chips, Local Law 30 language switcher, and `LL35 Trust & Data` drawer button.
2. **44/56 Split Desktop Workspace (Mobile: Sticky Map/Dossier Toggle):**
   - **Tab 1 (`Block Dossier`):** Tap Water & Lead card, Flood & Stormwater card, Permits card—each showing `OPEN DATA` source IDs, freshness timestamps, and isolated degraded-state banners.
   - **Tab 2 (`Rule Screeners`):** Interactive deterministic calculators (HWAP, Leak Forgiveness, ACP-5/7, USWR, 311 Triage) explicitly labeled `DETERMINISTIC RULE ENGINE · ZERO AI GUESSING`.
   - **Tab 3 (`Ask DEP (Cited)`):** Visually separates Deterministic Rule verdicts from Cited DEP Guidance, with clickable `[DOC]` / `[RULE]` / `[DATA]` citation popovers and a structured **Agency Boundary Refusal Banner** handing off to NYC 311.
3. **Interactive MapLibre GL Canvas:** Free light Positron vector basemap + parcel marker + toggleable layers (Rain Gardens, Catch Basins, FloodNet sensors) + floating legend.
4. **Slide-Over `LL35 Trust & Data` Drawer:** Anti-MyCity eval score, tiered cache freshness table (proving zero scraping), zero-PII/US-residency checklist, and downloadable OTI LL35 JSON.

## Contract Discipline
- Import ALL API types exclusively from `packages/contracts/ts/schema.ts` (never hand-edit or duplicate interfaces).
- Support `NEXT_PUBLIC_USE_FIXTURES=true` for instant offline/CI rendering against `fixtures/addresses/`.
