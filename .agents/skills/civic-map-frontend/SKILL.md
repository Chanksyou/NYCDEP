---
name: civic-map-frontend
description: Civic UI/UX, MapLibre GL geospatial visualization, WCAG 2.1 AA accessibility, and anti-AI-slop design standards for apps/web/. Load when building or evaluating the public-facing frontend.
---

# Civic Map & Public DEP Frontend Playbook

## Core Product Aesthetic (Anti-"AI Slop" Civic Standard)
- **Visual Identity:** Authoritative, calm, trustworthy NYC municipal utility aesthetic inspired by NYC Design System + high-craft cartographic journalism (deep harbor navy `#0B2545`, clean slate/paper surfaces `#F7F9FC`, reservoir teal `#0E7490`, flood-alert amber `#D97706`, lead-caution crimson `#B91C1C`, rain-garden emerald `#15803D`).
- **NO generic purple gradients, stock SaaS marketing fluff, or decorative fake charts.** Every pixel serves a real New Yorker checking their building.
- **Typography & Accessibility:** High contrast (WCAG 2.1 AA minimum 4.5:1), clear numeric hierarchy (`tabular-nums` for water quality readings, BBLs, and flood depths), keyboard-navigable forms, and responsive mobile-first layout (most NYC residents check 311/floods on their phone).

## Required Core Surfaces
1. **Address Search Hero + 5-Borough Instant Demo Chips:** Autocomplete backed by NYC GeoSearch + 1-click demo buttons for real NYC landmarks/neighborhoods (DEP HQ Queens, Bronx CB12, Gowanus/Sunset Park Brooklyn, Harlem/Manhattan, Staten Island) so evaluators and DEP leaders can explore in 1 click.
2. **Interactive MapLibre GL Block Explorer:** Zero-API-key vector basemap showing the selected parcel pin + nearby FloodNet sensors, Catch Basins, Rain Gardens/GI, and nearest Water Quality station with crisp layer toggles.
3. **Deterministic Building Dossier Cards:** Tap Water & Lead card, Flood & Stormwater card, Permits & Building Context card — each displaying explicit **Source Freshness timestamps** and graceful degraded-state banners if an upstream feed is offline.
4. **Interactive Deterministic Eligibility Wizards:** HWAP / Leak Forgiveness checker + Asbestos ACP-5/7 & USWR quick screener (clearly labeled *"Deterministic NYC DEP Rule Engine — Not AI-Guessed"*).
5. **Citation-Locked Multilingual AskDEP Panel:** Inline clickable `[DOC]` / `[RULE]` / `[DATA]` badges opening the exact source excerpt & `nyc.gov/dep` link, plus **Local Law 30 language switcher**.
6. **Public "AI Trust & Local Law 35" Transparency Drawer:** Displays live adversarial benchmark score, indexed DEP document versions, model card, and zero-PII notice.

## Contract Discipline
- Import ALL API types exclusively from `packages/contracts/ts/schema.ts` (never duplicate interfaces manually).
- Support `NEXT_PUBLIC_USE_FIXTURES=true` for instant offline/CI rendering against `fixtures/addresses/`.
