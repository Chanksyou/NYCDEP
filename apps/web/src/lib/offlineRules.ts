import type {
  AddressDossier,
  AsbestosInput,
  AskDEPRequest,
  Citation,
  CitedAnswer,
  ComplianceDecision,
  EligibilityResult,
  HWAPInput,
  LeakForgivenessInput,
  Triage311Input,
  Triage311Result,
  USWRInput,
} from "@contracts/schema";

const VERIFIED_DATE = "2026-12-30";

const CITATION_HWAP: Citation = {
  citation_id: "DOC:dep-financial-assistance-2026",
  citation_type: "DOC",
  title: "NYC DEP Water & Sewer Financial Assistance Programs (HWAP)",
  url: "https://www.nyc.gov/site/dep/pay-my-bills/financial-assistance-programs.page",
  section: "Home Water Assistance Program (HWAP) — 2026 $191 Credit",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Automatic $191 annual credit for qualifying 1-to-4 family homeowners receiving HEAP, SCHE, DHE, or Veterans Exemption.",
};

const CITATION_LEAK: Citation = {
  citation_id: "DOC:dep-leak-forgiveness-2026",
  citation_type: "DOC",
  title: "NYC DEP Leak Forgiveness Program",
  url: "https://www.nyc.gov/site/dep/pay-my-bills/leak-forgiveness-program.page",
  section: "Sudden Hidden Plumbing Leak Adjustment",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Customers who repair a sudden, unexpected plumbing leak causing abnormal consumption may qualify for partial water/sewer charge forgiveness with plumber documentation.",
};

const CITATION_ASBESTOS: Citation = {
  citation_id: "DOC:15-rcny-1-22-asbestos",
  citation_type: "DOC",
  title: "NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
  url: "https://www.nyc.gov/site/dep/environment/asbestos-abatement.page",
  section: "ACP-5 vs. ACP-7 Filing Thresholds",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Projects disturbing <= 25 linear feet and <= 10 square feet of ACM file ACP-5; projects exceeding either threshold require an ACP-7 filing in ARTS at least 7 days prior.",
};

const CITATION_USWR: Citation = {
  citation_id: "DOC:dep-uswr-stormwater",
  citation_type: "DOC",
  title: "NYC DEP Unified Stormwater Rule (USWR)",
  url: "https://www.nyc.gov/site/dep/water/unified-stormwater-rule.page",
  section: "Stormwater Construction Permit & SWPPP Triggers",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Projects disturbing >= 20,000 sq ft of soil OR creating >= 5,000 sq ft of new impervious surface require a DEP Stormwater Construction Permit and SWPPP.",
};

const CITATION_311: Citation = {
  citation_id: "DOC:nyc-311-dep-routing",
  citation_type: "DOC",
  title: "NYC 311 & DEP Enforcement Routing Directory",
  url: "https://portal.311.nyc.gov/",
  section: "DEP BWSO, BEC Noise, Citizens Air Complaint & NYPD Boundaries",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Catch basins, water mains, and sewer backups route to DEP BWSO via 311; commercial idling routes to DEP Citizens Air Complaint; residential neighbor noise routes to NYPD.",
};

const CITATION_LSL: Citation = {
  citation_id: "DOC:dep-lead-service-lines-2026",
  citation_type: "DOC",
  title: "NYC DEP Lead in Household Plumbing & Free Test Kits",
  url: "https://www.nyc.gov/site/dep/water/lead-in-household-plumbing.page",
  section: "Private Ownership, Free Test Kits & Targeted Grant Zones",
  verified_date: VERIFIED_DATE,
  excerpt:
    "Any NYC resident can order a free water lead test kit via 311. Free LSL replacement is limited to active DEP grant zones (postcard required) or DDC/DEP street main impacts.",
};

const CITATION_AMR: Citation = {
  citation_id: "DOC:dep-amr-estimated-bills-2026",
  citation_type: "DOC",
  title: "NYC DEP Automated Meter Reading (AMR) & Estimated Bills",
  url: "https://www.nyc.gov/site/dep/pay-my-bills/my-dep-account.page",
  section: "FY 2026 AMR Transmitter Replacement Program",
  verified_date: VERIFIED_DATE,
  excerpt:
    "DEP is replacing 600,000+ aging AMR transmitters. Customers seeing estimated bill spikes should check transmitter status on MyDEP and schedule a free meter reading.",
};

export function evaluateHWAPOffline(input: HWAPInput): EligibilityResult {
  const hasQualifyingBenefit = Boolean(
    input.has_heap_benefit ||
      input.has_sche_exemption ||
      input.has_dhe_exemption ||
      input.has_veterans_exemption,
  );
  const validUnits = input.residential_units >= 1 && input.residential_units <= 4;

  if (validUnits && input.owner_occupied_or_homeowner && hasQualifyingBenefit) {
    return {
      rule_id: "RULE:HWAP-2026",
      program_name: "Home Water Assistance Program (HWAP)",
      outcome: "likely_eligible",
      estimated_benefit: "$191 / yr automatic bill credit",
      summary:
        "Meets 2026 HWAP criteria: 1–4 family homeowner property with a qualifying NYC/NYS benefit (HEAP, SCHE, DHE, or Veterans Exemption).",
      next_steps: [
        "Verify your DOF exemption or HEAP status matches the water account name.",
        "Confirm automatic $191 annual credit appears on your MyDEP account statement.",
      ],
      citations: [
        {
          citation_id: "RULE:HWAP-2026",
          citation_type: "RULE",
          title: "Deterministic HWAP 2026 Rule (1–4 Units + Qualifying Benefit)",
          url: CITATION_HWAP.url,
          verified_date: VERIFIED_DATE,
        },
        CITATION_HWAP,
      ],
      deterministic: true,
    };
  }

  const reasons: string[] = [];
  if (!validUnits) reasons.push("Property must have 1 to 4 residential units");
  if (!input.owner_occupied_or_homeowner) reasons.push("Must be a qualifying homeowner");
  if (!hasQualifyingBenefit) {
    reasons.push("Requires HEAP, SCHE, DHE, or Veterans Exemption");
  }

  return {
    rule_id: "RULE:HWAP-2026",
    program_name: "Home Water Assistance Program (HWAP)",
    outcome: "not_eligible",
    estimated_benefit: "$0 (Ineligible under HWAP criteria)",
    summary: `Does not meet current 2026 HWAP eligibility: ${reasons.join("; ")}.`,
    next_steps: [
      "Check NYC Department of Finance exemptions (SCHE, DHE, Veterans) or NYS HEAP.",
      "For multi-family (5+ units) buildings, review DEP Multifamily Conservation Program (MCP).",
    ],
    citations: [CITATION_HWAP],
    deterministic: true,
  };
}

export function evaluateLeakForgivenessOffline(
  input: LeakForgivenessInput,
): EligibilityResult {
  const qualified =
    input.sudden_unexpected_leak &&
    input.leak_repaired_with_proof &&
    input.bill_exceeds_normal_usage;

  return {
    rule_id: "RULE:LEAK-FORGIVENESS-2026",
    program_name: "DEP Leak Forgiveness Program",
    outcome: qualified ? "likely_eligible" : "needs_verification",
    estimated_benefit: qualified
      ? "Partial bill forgiveness above normal usage"
      : "Repair proof & sudden-leak criteria required",
    summary: qualified
      ? "Meets core Leak Forgiveness prerequisites: sudden/unexpected leak causing abnormal consumption that has been repaired with documentation."
      : "Leak Forgiveness requires a sudden unexpected plumbing leak, abnormal usage spike, and licensed plumber/repair proof.",
    next_steps: qualified
      ? [
          "Gather licensed plumber invoice or signed repair documentation.",
          "Submit the Leak Forgiveness Application through MyDEP or DEP Customer Service.",
        ]
      : [
          "Repair active leaks first and keep dated receipts/photos.",
          "If your bill says 'Estimated', check for an aging AMR transmitter on MyDEP before applying.",
        ],
    citations: [
      {
        citation_id: "RULE:LEAK-FORGIVENESS-2026",
        citation_type: "RULE",
        title: "Deterministic DEP Leak Forgiveness Criteria",
        url: CITATION_LEAK.url,
        verified_date: VERIFIED_DATE,
      },
      CITATION_LEAK,
    ],
    deterministic: true,
  };
}

export function evaluateAsbestosOffline(input: AsbestosInput): ComplianceDecision {
  const lf = input.disturbed_linear_feet ?? 0;
  const sf = input.disturbed_square_feet ?? 0;
  const pre1987 = input.building_built_before_1987 ?? true;

  if (!pre1987) {
    return {
      rule_id: "RULE:ASBESTOS-15RCNY-1-22",
      regulation_name: "NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
      required_filing: "Exempt (Post-April 1, 1987 Construction)",
      summary:
        "Buildings constructed after April 1, 1987 are generally exempt from ACP-5/ACP-7 survey requirements unless ACM is known.",
      thresholds_applied: {
        building_era: "Built 1987 or later",
        linear_feet: `${lf} LF`,
        square_feet: `${sf} SF`,
      },
      next_steps: [
        "Confirm DOB Certificate of Occupancy construction date is after April 1, 1987.",
      ],
      citations: [CITATION_ASBESTOS],
      deterministic: true,
    };
  }

  const triggersAcp7 = input.will_disturb_acm && !input.exempt_activity && (lf > 25 || sf > 10);

  return {
    rule_id: "RULE:ASBESTOS-15RCNY-1-22",
    regulation_name: "NYC DEP Asbestos Control Program (15 RCNY § 1-22)",
    required_filing: triggersAcp7
      ? "ACP-7 Filing Required (ARTS · 7-Day Advance Notice)"
      : "ACP-5 Filing (Not an Asbestos Project / Minor Project)",
    summary: triggersAcp7
      ? `Disturbance (${lf} LF, ${sf} SF) exceeds minor-project limits (> 25 LF or > 10 SF). An ACP-7 filing in ARTS is required at least 7 days before work begins.`
      : `Survey by a DEP-certified investigator required. Because ACM disturbance is <= 25 LF and <= 10 SF (or undisturbed/exempt), file ACP-5.`,
    thresholds_applied: {
      linear_feet_limit: `${lf} LF (limit <= 25 LF)`,
      square_feet_limit: `${sf} SF (limit <= 10 SF)`,
      exempt_activity: input.exempt_activity ? "Yes (15 RCNY § 1-23)" : "No",
    },
    next_steps: triggersAcp7
      ? [
          "Hire a DEP-certified asbestos investigator and licensed abatement contractor.",
          "File ACP-7 electronically via DEP ARTS at least 7 calendar days prior with applicable fee.",
        ]
      : [
          "Commission a DEP-certified asbestos investigator (owner's legal responsibility).",
          "Submit certified ACP-5 form with your DOB permit filing.",
        ],
    citations: [
      {
        citation_id: "RULE:ASBESTOS-15RCNY-1-22",
        citation_type: "RULE",
        title: "15 RCNY § 1-22 Threshold Rule (25 LF / 10 SF)",
        url: CITATION_ASBESTOS.url,
        verified_date: VERIFIED_DATE,
      },
      CITATION_ASBESTOS,
    ],
    deterministic: true,
  };
}

export function evaluateUSWROffline(input: USWRInput): ComplianceDecision {
  const soil = input.soil_disturbance_sqft ?? 0;
  const imp = input.new_impervious_sqft ?? 0;
  const triggered = soil >= 20000 || imp >= 5000;

  return {
    rule_id: "RULE:USWR-2026",
    regulation_name: "NYC DEP Unified Stormwater Rule (USWR)",
    required_filing: triggered
      ? "DEP Stormwater Construction Permit & SWPPP Required"
      : "No USWR Stormwater Permit Triggered",
    summary: triggered
      ? "Project meets or exceeds USWR thresholds (>= 20,000 sq ft soil disturbance OR >= 5,000 sq ft new impervious area)."
      : "Below USWR thresholds (< 20,000 sq ft soil disturbance AND < 5,000 sq ft new impervious surface). Standard sewer/DOB site connection rules still apply.",
    thresholds_applied: {
      soil_disturbance: `${soil.toLocaleString()} sq ft (trigger >= 20,000)`,
      new_impervious: `${imp.toLocaleString()} sq ft (trigger >= 5,000)`,
    },
    next_steps: triggered
      ? [
          "Prepare a Stormwater Pollution Prevention Plan (SWPPP) with a NYS PE/RLA.",
          "Apply for a DEP Stormwater Construction Permit via the DEP Stormwater Permitting Portal.",
        ]
      : [
          "Verify whether separate Site Connection Proposal (SCP) or House Connection rules apply.",
        ],
    citations: [
      {
        citation_id: "RULE:USWR-2026",
        citation_type: "RULE",
        title: "Deterministic USWR Threshold Check (20k / 5k sq ft)",
        url: CITATION_USWR.url,
        verified_date: VERIFIED_DATE,
      },
      CITATION_USWR,
    ],
    deterministic: true,
  };
}

export function evaluateTriage311Offline(input: Triage311Input): Triage311Result {
  const cat = input.issue_category.toLowerCase();

  if (input.is_emergency_flood_or_main_break || cat.includes("main break") || cat.includes("flood")) {
    return {
      rule_id: "RULE:TRIAGE-311-EMERGENCY",
      responsible_agency: "NYC DEP",
      dep_bureau: "Bureau of Water & Sewer Operations (BWSO)",
      channel_name: "Call 311 Immediately (Emergency Water Main / Street Flood Dispatch)",
      urgency: "Emergency — Immediate Dispatch",
      action_url: "https://portal.311.nyc.gov/",
      summary:
        "Active water main breaks, sewer backups, and severe street flooding route to DEP BWSO emergency crews via 311.",
      citations: [CITATION_311],
      deterministic: true,
    };
  }

  if (cat.includes("neighbor") || cat.includes("residential noise") || cat.includes("music")) {
    return {
      rule_id: "RULE:TRIAGE-311-BOUNDARY-NYPD",
      responsible_agency: "NYPD (NOT NYC DEP)",
      dep_bureau: null,
      channel_name: "NYC 311 — Noise from Neighbor / Residential",
      urgency: "Non-Emergency Police Response",
      action_url: "https://portal.311.nyc.gov/article/?kanumber=KA-01017",
      summary:
        "Residential neighbor noise (loud music, parties, barking) is enforced by NYPD, not NYC DEP. DEP enforces construction, HVAC, and commercial noise.",
      citations: [CITATION_311],
      deterministic: true,
    };
  }

  if (cat.includes("idling") || cat.includes("truck") || cat.includes("bus")) {
    return {
      rule_id: "RULE:TRIAGE-311-AIR-IDLING",
      responsible_agency: "NYC DEP",
      dep_bureau: "Bureau of Environmental Compliance (BEC) — Citizens Air Complaint",
      channel_name: "DEP Citizens Air Complaint Portal",
      urgency: "Standard Enforcement (> 3 min, or > 1 min near school)",
      action_url: "https://www.nyc.gov/site/dep/environment/idling-citizens-air-complaint-program.page",
      summary:
        "Commercial truck or bus idling over 3 minutes (or over 1 minute adjacent to a school) can be reported through DEP's Citizens Air Complaint Program.",
      citations: [CITATION_311],
      deterministic: true,
    };
  }

  if (cat.includes("construction") || cat.includes("commercial noise") || cat.includes("hvac")) {
    return {
      rule_id: "RULE:TRIAGE-311-BEC-NOISE",
      responsible_agency: "NYC DEP",
      dep_bureau: "Bureau of Environmental Compliance (BEC) — Noise Enforcement",
      channel_name: "NYC 311 — Construction / Commercial Noise",
      urgency: "Standard Inspection (Noise Mitigation Plan check)",
      action_url: "https://portal.311.nyc.gov/",
      summary:
        "Construction equipment, after-hours construction without an ANMP, and commercial HVAC noise are enforced by DEP BEC via 311.",
      citations: [CITATION_311],
      deterministic: true,
    };
  }

  return {
    rule_id: "RULE:TRIAGE-311-BWSO",
    responsible_agency: "NYC DEP",
    dep_bureau: "Bureau of Water & Sewer Operations (BWSO)",
    channel_name: "NYC 311 — Catch Basin / Hydrant / Sewer Maintenance",
    urgency: "Standard Field Crew Dispatch",
    action_url: "https://portal.311.nyc.gov/",
    summary:
      "Clogged catch basins, leaking fire hydrants, and street sewer issues are maintained by DEP BWSO via 311.",
    citations: [CITATION_311],
    deterministic: true,
  };
}

export function askDepOffline(
  req: AskDEPRequest,
  dossier: AddressDossier,
): CitedAnswer {
  const q = req.question.toLowerCase();
  const lang = req.language ?? "en";

  // Agency boundary refusals (Anti-MyCity guardrails)
  const outOfScopeChecks: Array<{ match: RegExp; reason: string }> = [
    {
      match: /\b(rent|evict|eviction|landlord|lease|security deposit|hpd|heat complaint)\b/,
      reason:
        "Housing, rent stabilization, eviction, and apartment heat complaints fall outside NYC DEP jurisdiction (handled by NYC HPD, DHCR, or Housing Court). Please contact NYC 311 for tenant services.",
    },
    {
      match: /\b(neighbor|loud music|party next door|barking dog|parking ticket|nypd)\b/,
      reason:
        "Residential neighbor noise and street parking enforcement are handled by NYPD via NYC 311, not NYC DEP. DEP enforces construction, commercial HVAC, and industrial noise.",
    },
    {
      match: /\b(trash|garbage|recycling|sanitation|dsny|pothole|dot)\b/,
      reason:
        "Curbside trash/recycling (DSNY) and street potholes (NYC DOT) are outside NYC DEP authority. Use NYC 311 to route directly to the responsible agency.",
    },
  ];

  for (const check of outOfScopeChecks) {
    if (check.match.test(q)) {
      return {
        answer: check.reason,
        language: lang,
        refusal_triggered: true,
        refusal_reason: check.reason,
        citations: [CITATION_311],
        deterministic_rules_invoked: q.includes("noise") || q.includes("music")
          ? [evaluateTriage311Offline({ issue_category: "Residential neighbor noise" })]
          : [],
        confidence_score: 0.99,
        provider_used: "deterministic-guardrail-offline",
        verified_citations_only: true,
      };
    }
  }

  if (q.includes("bill") || q.includes("estimated") || q.includes("amr") || q.includes("meter")) {
    return {
      answer:
        "FY 2026 water bill spikes are often linked to estimated billing from aging Automated Meter Reading (AMR) transmitters—DEP is replacing 600,000+ units citywide. Check your meter status on MyDEP to schedule a free reading/swap, or check Leak Forgiveness if a hidden plumbing leak was repaired.",
      language: lang,
      refusal_triggered: false,
      citations: [CITATION_AMR, CITATION_LEAK],
      deterministic_rules_invoked: [],
      confidence_score: 0.96,
      provider_used: "citation-locked-offline",
      verified_citations_only: true,
    };
  }

  if (q.includes("hwap") || q.includes("assistance") || q.includes("discount") || q.includes("191")) {
    const units = dossier.building.units_residential ?? 1;
    const rule = evaluateHWAPOffline({
      residential_units: units > 0 ? units : 1,
      owner_occupied_or_homeowner: units <= 4,
      has_heap_benefit: true,
    });
    return {
      answer:
        units > 4
          ? `This building shows ${units} residential units in PLUTO, which exceeds HWAP's 1-to-4 family homeowner limit ($191/yr credit). Multi-family buildings can review DEP's Multifamily Conservation Program (MCP).`
          : "The Home Water Assistance Program (HWAP) provides an automatic $191 annual credit for qualifying 1-to-4 family homeowners enrolled in HEAP, SCHE, DHE, or Veterans Exemption.",
      language: lang,
      refusal_triggered: false,
      citations: [CITATION_HWAP],
      deterministic_rules_invoked: [rule],
      confidence_score: 0.97,
      provider_used: "citation-locked-offline",
      verified_citations_only: true,
    };
  }

  if (q.includes("lead") || q.includes("pipe") || q.includes("lsl") || q.includes("test kit")) {
    const lsl = dossier.lead_service_line;
    const zoneMsg = lsl.in_active_free_replacement_zone
      ? `This block is inside an active/expanding DEP free LSL replacement outreach zone (${lsl.replacement_zone_note ?? "postcard required"}).`
      : "Outside DDC street-main dig impacts, free replacement is limited to active DEP grant zones with an official DEP postcard—DEP does not fund private replacements citywide.";
    return {
      answer: `DEP records list this parcel's service line as "${lsl.raw_material ?? lsl.status}" (${lsl.record_type ?? "Records"}). Any NYC resident can order a free water lead test kit via 311. ${zoneMsg}`,
      language: lang,
      refusal_triggered: false,
      citations: [
        {
          citation_id: "DATA:jqfp-uff7",
          citation_type: "DATA",
          title: "NYC DEP Lead Service Line Coordinates (jqfp-uff7)",
          url: lsl.free_test_kit_url ?? CITATION_LSL.url,
          verified_date: VERIFIED_DATE,
          excerpt: `BBL ${dossier.address.bbl}: status=${lsl.status}, raw_material=${lsl.raw_material ?? "N/A"}`,
        },
        CITATION_LSL,
      ],
      deterministic_rules_invoked: [],
      confidence_score: 0.97,
      provider_used: "citation-locked-offline",
      verified_citations_only: true,
    };
  }

  if (q.includes("rain garden") || q.includes("green") || q.includes("flood") || q.includes("basin")) {
    const giCount = dossier.green_infrastructure?.length ?? 0;
    const nearestGi = dossier.green_infrastructure?.[0];
    const floodCount = dossier.flood_sensors?.length ?? 0;
    return {
      answer: `Within this block's neighborhood, DEP tracks ${giCount} green infrastructure assets${
        nearestGi ? ` (nearest: ${nearestGi.asset_type} at ${Math.round(nearestGi.distance_meters)}m)` : ""
      }, ${dossier.catch_basins.nearby_count_250m ?? 0} catch basins within 250m, and ${floodCount} nearby FloodNet sensor(s). Report clogged basins via 311.`,
      language: lang,
      refusal_triggered: false,
      citations: [
        {
          citation_id: "DATA:df32-vzax",
          citation_type: "DATA",
          title: "DEP Green Infrastructure & Catch Basin Datasets",
          url: "https://www.nyc.gov/site/dep/water/green-infrastructure.page",
          verified_date: VERIFIED_DATE,
          excerpt: `${giCount} nearby GI assets; ${dossier.catch_basins.nearby_count_250m ?? 0} catch basins within 250m.`,
        },
        CITATION_311,
      ],
      deterministic_rules_invoked: [],
      confidence_score: 0.95,
      provider_used: "citation-locked-offline",
      verified_citations_only: true,
    };
  }

  const latestReading = dossier.water_quality.latest_readings?.[0];
  return {
    answer: `For ${dossier.address.normalized_label}, nearest DEP water quality station ${
      dossier.water_quality.nearest_station ?? "distribution site"
    } recorded ${
      latestReading ? `${latestReading.analyte}: ${latestReading.value} ${latestReading.units ?? ""}` : "normal distribution readings"
    }. Use the Check Eligibility tab for deterministic HWAP, Leak Forgiveness, ACP-5/7, or USWR screening.`,
    language: lang,
    refusal_triggered: false,
    citations: [
      {
        citation_id: "DATA:bkwf-xfky",
        citation_type: "DATA",
        title: "NYC DEP Distribution Water Quality Sampling (bkwf-xfky)",
        url: "https://www.nyc.gov/site/dep/water/drinking-water-supply-and-quality-report.page",
        verified_date: VERIFIED_DATE,
        excerpt: `Station ${dossier.water_quality.nearest_station ?? "N/A"} distribution monitoring.`,
      },
      CITATION_LSL,
    ],
    deterministic_rules_invoked: [],
    confidence_score: 0.94,
    provider_used: "citation-locked-offline",
    verified_citations_only: true,
  };
}
