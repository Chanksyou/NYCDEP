/* AUTO-GENERATED FILE — DO NOT HAND-EDIT.
 * Source of truth: packages/contracts/python/dep_contracts/
 * Regenerate with: make codegen
 */

export interface AddressDossier {
  address: AddressResolution;
  building: BuildingContext;
  lead_service_line: LeadServiceLineStatus;
  water_quality: WaterQualitySummary;
  flood_sensors?: FloodNetSensorSummary[];
  catch_basins: CatchBasinSummary;
  green_infrastructure?: GreenInfraAsset[];
  nearest_outfall?: OutfallSummary | null;
  recent_permits?: PermitRecord[];
  complaints_311: Complaint311Summary;
  sources?: SourceFreshness[];
}

export interface AddressResolution {
  query: string;
  normalized_label: string;
  borough: Borough;
  bbl: string;
  bin?: string | null;
  zip_code?: string | null;
  community_district?: string | null;
  coordinates: Coordinates;
}

export interface AsbestosInput {
  building_built_before_1987?: boolean;
  will_disturb_acm: boolean;
  disturbed_linear_feet?: number;
  disturbed_square_feet?: number;
  exempt_activity?: boolean;
}

export interface AskDEPRequest {
  question: string;
  bbl?: string | null;
  language?: LanguageCode;
}

export type Borough = "Manhattan" | "Bronx" | "Brooklyn" | "Queens" | "Staten Island";

export interface BuildingContext {
  year_built?: number | null;
  pre_1961_lead_era?: boolean | null;
  building_class?: string | null;
  units_residential?: number | null;
  ejnyc_priority_area?: boolean | null;
}

export interface CatchBasinPoint {
  unit_id: string;
  distance_meters: number;
  coordinates: Coordinates;
}

export interface CatchBasinSummary {
  nearby_count_250m?: number;
  nearest_unit_id?: string | null;
  nearest_distance_meters?: number | null;
  nearby_points?: CatchBasinPoint[];
}

export interface Citation {
  citation_id: string;
  citation_type: CitationType;
  title: string;
  url: string;
  section?: string | null;
  verified_date: string;
  excerpt?: string | null;
}

export type CitationType = "DATA" | "RULE" | "DOC";

export interface CitedAnswer {
  answer: string;
  language?: LanguageCode;
  refusal_triggered?: boolean;
  refusal_reason?: string | null;
  citations?: Citation[];
  deterministic_rules_invoked?: Array<EligibilityResult | ComplianceDecision | Triage311Result>;
  confidence_score: number;
  provider_used: string;
  verified_citations_only?: boolean;
}

export interface Complaint311Summary {
  total_90d_within_400m?: number;
  top_complaint_types?: Record<string, number>;
}

export interface ComplianceDecision {
  rule_id: string;
  regulation_name: string;
  required_filing: string;
  summary: string;
  thresholds_applied?: Record<string, string>;
  next_steps?: string[];
  citations?: Citation[];
  deterministic?: boolean;
}

export interface Coordinates {
  lat: number;
  lon: number;
}

export type EligibilityOutcome = "likely_eligible" | "not_eligible" | "needs_verification";

export interface EligibilityResult {
  rule_id: string;
  program_name: string;
  outcome: EligibilityOutcome;
  estimated_benefit?: string | null;
  summary: string;
  next_steps?: string[];
  citations?: Citation[];
  deterministic?: boolean;
}

export interface EvalCategoryScore {
  category: string;
  passed: number;
  total: number;
  pass_rate: number;
}

export interface EvalSummary {
  run_id: string;
  evaluated_at_utc: string;
  evaluator_model: string;
  total_cases: number;
  passed_cases: number;
  overall_pass_rate: number;
  categories?: EvalCategoryScore[];
}

export interface FloodNetSensorSummary {
  deployment_id: string;
  sensor_name: string;
  distance_meters: number;
  recent_event_count?: number;
  max_depth_inches?: number | null;
  last_event_date?: string | null;
  elevation_offset_note?: string | null;
  coordinates?: Coordinates | null;
}

export interface GreenInfraAsset {
  asset_id: string;
  asset_type: string;
  status: string;
  sewer_type?: string | null;
  project_name?: string | null;
  distance_meters: number;
  coordinates: Coordinates;
}

export interface HWAPInput {
  residential_units: number;
  owner_occupied_or_homeowner: boolean;
  has_heap_benefit?: boolean;
  has_sche_exemption?: boolean;
  has_dhe_exemption?: boolean;
  has_veterans_exemption?: boolean;
}

export interface LL35ModelCard {
  tool_name: string;
  target_agency?: string;
  material_public_impact?: boolean;
  purpose: string;
  computational_architecture: string;
  model_provider: string;
  open_weight_compatible?: boolean;
  us_data_residency?: boolean;
  pii_stored?: boolean;
  data_sources?: string[];
  corpus_last_verified: string;
  human_oversight_policy: string;
  known_limitations?: string[];
  modification_history?: string[];
  latest_eval_summary?: EvalSummary | null;
}

export type LanguageCode = "en" | "es" | "zh-Hans" | "ru" | "bn" | "ht" | "ko" | "ar" | "ur" | "fr" | "pl";

export interface LeadServiceLineStatus {
  status: LeadStatus;
  raw_material?: string | null;
  record_type?: string | null;
  city_owned?: boolean | null;
  in_active_free_replacement_zone?: boolean;
  replacement_zone_note?: string | null;
  free_test_kit_url?: string;
}

export type LeadStatus = "lead" | "potential_lead" | "galvanized_requiring_replacement" | "unknown" | "not_lead";

export interface LeakForgivenessInput {
  sudden_unexpected_leak: boolean;
  leak_repaired_with_proof: boolean;
  bill_exceeds_normal_usage: boolean;
}

export interface OutfallSummary {
  unit_id: string;
  outfall_type?: string | null;
  receiving_water?: string | null;
  treatment_plant?: string | null;
  distance_meters: number;
  coordinates?: Coordinates | null;
}

export interface PermitRecord {
  permit_number: string;
  application_type: string;
  request_status: string;
  issuance_date?: string | null;
}

export interface SourceFreshness {
  source_id: string;
  source_name: string;
  status: SourceStatus;
  fetched_at_utc: string;
  record_count?: number;
  note?: string | null;
}

export type SourceStatus = "live" | "fixture" | "degraded" | "unavailable";

export interface Triage311Input {
  issue_category: string;
  borough?: Borough | null;
  is_emergency_flood_or_main_break?: boolean;
}

export interface Triage311Result {
  rule_id: string;
  responsible_agency: string;
  dep_bureau?: string | null;
  channel_name: string;
  urgency: string;
  action_url: string;
  summary: string;
  citations?: Citation[];
  deterministic?: boolean;
}

export interface USWRInput {
  soil_disturbance_sqft?: number;
  new_impervious_sqft?: number;
}

export interface WaterQualityReading {
  analyte: string;
  value: string;
  units?: string | null;
  sample_datetime: string;
  site_station: string;
  system?: string | null;
}

export interface WaterQualitySummary {
  nearest_station?: string | null;
  supply_system?: string | null;
  latest_readings?: WaterQualityReading[];
}
