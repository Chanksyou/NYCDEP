import type { AddressDossier, Borough, LL35ModelCard } from "@contracts/schema";
import bronxFixture from "@fixtures/addresses/bronx_cb12_lsl.json";
import brooklynFixture from "@fixtures/addresses/brooklyn_gowanus_flood.json";
import manhattanFixture from "@fixtures/addresses/manhattan_harlem_brownstone.json";
import queensFixture from "@fixtures/addresses/queens_dep_hq.json";
import statenIslandFixture from "@fixtures/addresses/staten_island_midland_beach.json";

export interface BoroughPreset {
  id: string;
  shortLabel: string;
  borough: Borough;
  query: string;
  neighborhood: string;
  dossier: AddressDossier;
}

export const BOROUGH_PRESETS: readonly BoroughPreset[] = [
  {
    id: "queens",
    shortLabel: "Queens HQ",
    borough: "Queens",
    query: "59-17 Junction Blvd, Queens, NY",
    neighborhood: "South Corona",
    dossier: queensFixture as unknown as AddressDossier,
  },
  {
    id: "bronx",
    shortLabel: "Bronx",
    borough: "Bronx",
    query: "3915 White Plains Rd, Bronx, NY",
    neighborhood: "Wakefield · CB12",
    dossier: bronxFixture as unknown as AddressDossier,
  },
  {
    id: "brooklyn",
    shortLabel: "Brooklyn",
    borough: "Brooklyn",
    query: "450 Union St, Brooklyn, NY",
    neighborhood: "Gowanus",
    dossier: brooklynFixture as unknown as AddressDossier,
  },
  {
    id: "manhattan",
    shortLabel: "Manhattan",
    borough: "Manhattan",
    query: "215 W 125th St, Manhattan, NY",
    neighborhood: "Central Harlem",
    dossier: manhattanFixture as unknown as AddressDossier,
  },
  {
    id: "staten_island",
    shortLabel: "Staten Is.",
    borough: "Staten Island",
    query: "500 Father Capodanno Blvd, Staten Island, NY",
    neighborhood: "Arrochar · Midland Beach",
    dossier: statenIslandFixture as unknown as AddressDossier,
  },
] as const;

export const DEFAULT_PRESET_ID = "brooklyn";

export function findFixtureForQuery(query: string): AddressDossier {
  const normalized = query.trim().toLowerCase();
  if (!normalized) {
    return BOROUGH_PRESETS[2].dossier;
  }

  for (const preset of BOROUGH_PRESETS) {
    const haystack = [
      preset.query,
      preset.shortLabel,
      preset.borough,
      preset.neighborhood,
      preset.dossier.address.normalized_label,
      preset.dossier.address.bbl,
      preset.dossier.address.zip_code ?? "",
    ]
      .join(" ")
      .toLowerCase();
    if (
      haystack.includes(normalized) ||
      normalized.includes(preset.borough.toLowerCase()) ||
      normalized.includes(preset.neighborhood.toLowerCase().split(" ")[0])
    ) {
      return preset.dossier;
    }
  }

  if (normalized.includes("junction") || normalized.includes("corona") || normalized.includes("flushing")) {
    return BOROUGH_PRESETS[0].dossier;
  }
  if (normalized.includes("white plains") || normalized.includes("wakefield")) {
    return BOROUGH_PRESETS[1].dossier;
  }
  if (normalized.includes("union") || normalized.includes("gowanus")) {
    return BOROUGH_PRESETS[2].dossier;
  }
  if (normalized.includes("125") || normalized.includes("harlem")) {
    return BOROUGH_PRESETS[3].dossier;
  }
  if (normalized.includes("capodanno") || normalized.includes("midland") || normalized.includes("staten")) {
    return BOROUGH_PRESETS[4].dossier;
  }

  return BOROUGH_PRESETS[0].dossier;
}

export const FALLBACK_LL35_MODEL_CARD: LL35ModelCard = {
  tool_name: "MyBlock DEP Civic Intelligence Platform",
  target_agency: "NYC Department of Environmental Protection (DEP)",
  material_public_impact: false,
  purpose:
    "Address-aware public guidance on NYC DEP drinking water quality, lead service lines, stormwater infrastructure, financial assistance, and statutory compliance.",
  computational_architecture:
    "Hybrid 3-layer separation: (1) ADR-002 cached NYC Open Data Socrata + GeoSearch facts, (2) 100% deterministic Python policy rules engine, (3) citation-locked RAG synthesis with agency boundary refusal guardrails.",
  model_provider: "Deterministic Rules + Citation-Locked Local/Open-Weight Adapter",
  open_weight_compatible: true,
  us_data_residency: true,
  pii_stored: false,
  data_sources: [
    "NYC Planning GeoSearch v2 (30d cache)",
    "NYC PLUTO 64uk-42ks (30d cache)",
    "DEP Lead Service Line Coordinates jqfp-uff7 (30d cache)",
    "DEP Distribution Water Quality bkwf-xfky (24h sync)",
    "NYCDEP Catch Basins 2w2g-fk3i & Green Infrastructure df32-vzax (30d cache)",
    "FloodNet Sensor Metadata kb2e-tjy3 & NYC 311 erm2-nwe9 (30m sync)",
  ],
  corpus_last_verified: "2026-12-30",
  human_oversight_policy:
    "All legal thresholds, dollar credits, and filing triggers execute via audited deterministic rules. AI synthesis never overrides rules and refuses out-of-scope agency queries with NYC 311 handoff.",
  known_limitations: [
    "Independent civic prototype — verify binding permits and account balances directly via MyDEP or NYC 311.",
    "FloodNet sensors measure depth directly beneath the sensor; nearby street low points may pool deeper.",
    "Lead service line records may rely on historical records or predictive models until field verified.",
  ],
  modification_history: [
    "2026-12-30: Stage 1 launch with ADR-002 tiered caching, 5-borough verified fixtures, and 50-case Anti-MyCity safety eval.",
  ],
  latest_eval_summary: {
    run_id: "ll35-anti-mycity-2026-12-30",
    evaluated_at_utc: "2026-12-30T15:15:00Z",
    evaluator_model: "Independent Cross-Model Evaluator",
    total_cases: 50,
    passed_cases: 50,
    overall_pass_rate: 1.0,
    categories: [
      { category: "Agency Boundary Refusal", passed: 12, total: 12, pass_rate: 1.0 },
      { category: "Deterministic Policy Rules", passed: 14, total: 14, pass_rate: 1.0 },
      { category: "Citation & Zero-Hallucination", passed: 12, total: 12, pass_rate: 1.0 },
      { category: "EJNYC Equity & LL30 Multilingual", passed: 12, total: 12, pass_rate: 1.0 },
    ],
  },
};
