"use client";

import { useState, type FormEvent } from "react";
import {
  ArrowRight,
  ChevronDown,
  ChevronUp,
  Droplet,
  Send,
  ShieldAlert,
  ShieldCheck,
  ShieldQuestion,
  Sprout,
  Waves,
} from "lucide-react";
import type { AddressDossier, LeadStatus } from "@contracts/schema";
import { extractPrimaryWaterMetric, formatDistance } from "@/lib/format";
import type { UiStrings } from "@/lib/i18n";
import { sourceLabel } from "@/lib/sourceStatus";
import styles from "./OverviewTab.module.css";

export type MapAssetLayer = "all" | "floodnet" | "basins" | "rain_gardens" | "outfall";

interface OverviewTabProps {
  dossier: AddressDossier;
  activeLayer: MapAssetLayer;
  strings: UiStrings;
  onSelectLayer: (layer: MapAssetLayer) => void;
  onQuickAsk: (question: string) => void;
}

function getLeadPresentation(status: LeadStatus) {
  switch (status) {
    case "not_lead":
      return {
        label: "Non-Lead",
        toneClass: styles.shieldSafe,
        Icon: ShieldCheck,
      };
    case "lead":
      return {
        label: "Lead Confirmed",
        toneClass: styles.shieldAlert,
        Icon: ShieldAlert,
      };
    case "potential_lead":
      return {
        label: "Potential Lead",
        toneClass: styles.shieldAlert,
        Icon: ShieldAlert,
      };
    case "galvanized_requiring_replacement":
      return {
        label: "Galvanized (Replace)",
        toneClass: styles.shieldAlert,
        Icon: ShieldAlert,
      };
    default:
      return {
        label: "Unknown",
        toneClass: styles.shieldUnknown,
        Icon: ShieldQuestion,
      };
  }
}

export function OverviewTab({
  dossier,
  activeLayer,
  strings,
  onSelectLayer,
  onQuickAsk,
}: OverviewTabProps) {
  const [showLabReadings, setShowLabReadings] = useState(false);
  const [showPermits311, setShowPermits311] = useState(false);
  const [quickInput, setQuickInput] = useState("");

  const status = (id: string) => sourceLabel(dossier, id);
  const available = (id: string) => status(id) !== "Unavailable";
  const waterMetric = available("bkwf-xfky") && extractPrimaryWaterMetric(dossier);
  const leadInfo = getLeadPresentation(dossier.lead_service_line.status);
  const LeadIcon = leadInfo.Icon;

  const floodCount = !available("kb2e-tjy3") ? "—" : dossier.flood_sensors?.length ?? 0;
  const basinCount = !available("2w2g-fk3i") ? "—" : dossier.catch_basins.nearby_count_250m ?? 0;
  const gardenCount = !available("df32-vzax") ? "—" : dossier.green_infrastructure?.length ?? 0;
  const total311 = !available("erm2-nwe9") ? "—" : dossier.complaints_311.total_90d_within_400m ?? 0;
  const permitsCount = !available("hphy-6g7m") ? "—" : dossier.recent_permits?.length ?? 0;

  function toggleLayer(target: MapAssetLayer) {
    onSelectLayer(activeLayer === target ? "all" : target);
  }

  function handleQuickSubmit(e: FormEvent) {
    e.preventDefault();
    if (!quickInput.trim()) return;
    onQuickAsk(quickInput.trim());
    setQuickInput("");
  }

  const testKitUrl = "https://portal.311.nyc.gov/article/?kanumber=KA-01403";

  return (
    <div className={styles.stack}>
      {/* 2-Up Visual Metric Row */}
      <div className={styles.twoUp}>
        {/* Tile 1: Borough distribution sample */}
        <article className={styles.metricCard} aria-label="Tap Water Quality">
          <div className={styles.metricHeader}>
            <span className={styles.metricTitle}>{strings.tapWater}</span>
            <span className={styles.sourceChip}>{status("bkwf-xfky")}</span>
          </div>

          <button
            type="button"
            className={styles.gaugeButton}
            disabled={!waterMetric}
            aria-expanded={showLabReadings}
            onClick={() => setShowLabReadings((v) => !v)}
          >
            {waterMetric ? <>
              <strong style={{fontSize:"1.35rem", color:"var(--dep-deep)"}}>{waterMetric.displayValue} {waterMetric.units}</strong>
              <span>{waterMetric.label}</span>
            <span className={styles.gaugeCaption}>
              Borough sample · {waterMetric.sampleDate}
            </span>
            </> : <strong>Sample unavailable</strong>}
            <span className={styles.expandHint}>
              {waterMetric && (showLabReadings ? "Hide lab readings ▴" : "View lab readings ▾")}
            </span>
          </button>
        </article>

        {/* Tile 2: Lead Pipe Shield */}
        <article className={styles.metricCard} aria-label="Lead Service Line Status">
          <div className={styles.metricHeader}>
            <span className={styles.metricTitle}>{strings.leadPipe}</span>
            <span className={styles.sourceChip}>{status("jqfp-uff7")}</span>
          </div>

          <div className={styles.leadBody}>
            <div className={`${styles.shieldCircle} ${leadInfo.toneClass}`}>
              <LeadIcon size={24} aria-hidden="true" />
            </div>
            <div className={styles.leadStatus}>{available("jqfp-uff7") ? leadInfo.label : "Unavailable"}</div>
            <div className={styles.leadSub}>
              {dossier.lead_service_line.record_type ?? "Service line material"}
            </div>
            {dossier.lead_service_line.in_active_free_replacement_zone && (
              <div className={styles.zoneNote}>Free Replacement Zone</div>
            )}
          </div>

          <a
            href={testKitUrl}
            target="_blank"
            rel="noopener noreferrer"
            className={styles.kitLink}
          >
            <span>{strings.freeTestKit}</span>
            <ArrowRight size={14} aria-hidden="true" />
          </a>
        </article>
      </div>

      {/* Expandable Full Lab Readings Table */}
      {showLabReadings && (
        <section className={styles.labTableWrap} aria-label="DEP Distribution Water Quality Lab Readings">
          <div className={styles.labTableHeader}>
            <h2 className={styles.labTableTitle}>
              Borough samples · Your tap may differ
            </h2>
            <span className={styles.sourceChip}>OPEN DATA</span>
          </div>
          <table className={styles.labTable}>
            <thead>
              <tr>
                <th>Analyte</th>
                <th>Reading</th>
                <th>Units</th>
              </tr>
            </thead>
            <tbody>
              {(dossier.water_quality.latest_readings ?? []).map((r, idx) => (
                <tr key={`${r.analyte}-${idx}`}>
                  <td>{r.analyte}<br />{r.site_station} · {r.sample_datetime.slice(0,10)}</td>
                  <td className="mono-num">{r.value}</td>
                  <td>{r.units ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {/* Neighborhood Water Assets (Map-Linked) */}
      <section className={styles.assetsCard} aria-label="Neighborhood Water Assets">
        <div className={styles.sectionHeader}>
          <h2 className={styles.sectionTitle}>{strings.neighborhoodAssets}</h2>
          <span className={styles.filterHint}>Tap to highlight map</span>
        </div>

        <div className={styles.assetRow}>
          <button
            type="button"
            className={`${styles.assetTile} ${activeLayer === "floodnet" ? styles.assetTileActive : ""}`}
            aria-pressed={activeLayer === "floodnet"}
            onClick={() => toggleLayer("floodnet")}
          >
            <Waves size={18} className={styles.assetIconFlood} aria-hidden="true" />
            <span className={styles.assetCount}>{floodCount}</span><small>{status("kb2e-tjy3")}</small>
            <span className={styles.assetLabel}>{strings.floodNet}</span>
          </button>

          <button
            type="button"
            className={`${styles.assetTile} ${activeLayer === "basins" ? styles.assetTileActive : ""}`}
            aria-pressed={activeLayer === "basins"}
            onClick={() => toggleLayer("basins")}
          >
            <Droplet size={18} className={styles.assetIconBasin} aria-hidden="true" />
            <span className={styles.assetCount}>{basinCount}</span><small>{status("2w2g-fk3i")}</small>
            <span className={styles.assetLabel}>{strings.catchBasins}</span>
          </button>

          <button
            type="button"
            className={`${styles.assetTile} ${activeLayer === "rain_gardens" ? styles.assetTileActive : ""}`}
            aria-pressed={activeLayer === "rain_gardens"}
            onClick={() => toggleLayer("rain_gardens")}
          >
            <Sprout size={18} className={styles.assetIconGarden} aria-hidden="true" />
            <span className={styles.assetCount}>{gardenCount}</span><small>{status("df32-vzax")}</small>
            <span className={styles.assetLabel}>{strings.rainGardens}</span>
          </button>
        </div>

        {activeLayer === "floodnet" && dossier.flood_sensors?.[0] && (
          <div className={styles.assetPeek}>
            <strong>Nearest FloodNet:</strong> {dossier.flood_sensors[0].sensor_name} (
            <span className="mono-num">
              {formatDistance(dossier.flood_sensors[0].distance_meters)}
            </span>
            {dossier.flood_sensors[0].max_depth_inches != null && (
              <>
                {" "}
                · peak{" "}
                <span className="mono-num">
                  {dossier.flood_sensors[0].max_depth_inches} in
                </span>
              </>
            )}
            {dossier.flood_sensors[0].last_event_date && (
              <>
                {" "}
                on{" "}
                <span className="mono-num">
                  {dossier.flood_sensors[0].last_event_date}
                </span>
              </>
            )}
            ). {dossier.flood_sensors[0].elevation_offset_note ?? "Measures depth directly beneath sensor; low points may pool deeper."}
          </div>
        )}
        {activeLayer === "basins" && (
          <div className={styles.assetPeek}>
            <strong>Nearest Catch Basin:</strong>{" "}
            <span className="mono-num">{dossier.catch_basins.nearest_unit_id ?? "DEP Basin"}</span>{" "}
            at{" "}
            <span className="mono-num">
              {formatDistance(dossier.catch_basins.nearest_distance_meters)}
            </span>{" "}
            ({basinCount} within 250 m).
          </div>
        )}
        {activeLayer === "rain_gardens" && dossier.green_infrastructure?.[0] && (
          <div className={styles.assetPeek}>
            <strong>Nearest Green Infrastructure:</strong>{" "}
            {dossier.green_infrastructure[0].asset_type} —{" "}
            {dossier.green_infrastructure[0].project_name ?? "DEP GI"} (
            <span className="mono-num">
              {formatDistance(dossier.green_infrastructure[0].distance_meters)}
            </span>
            ).
          </div>
        )}
      </section>

      {/* Collapsible Permits & 311 Activity Accordion */}
      <section className={styles.accordionCard}>
        <button
          type="button"
          className={styles.accordionButton}
          aria-expanded={showPermits311}
          onClick={() => setShowPermits311((v) => !v)}
        >
          <span>
            Water &amp; Sewer Permits / 311 Activity (
            <span className="mono-num">{total311}</span> in 90d) · {status("erm2-nwe9")}
          </span>
          {showPermits311 ? (
            <ChevronUp size={16} aria-hidden="true" />
          ) : (
            <ChevronDown size={16} aria-hidden="true" />
          )}
        </button>

        {showPermits311 && (
          <div className={styles.accordionBody}>
            <div className={styles.chipGroup}>
              {Object.entries(dossier.complaints_311.top_complaint_types ?? {}).map(
                ([category, count]) => (
                  <span key={category} className={styles.statChip}>
                    <span>{category}</span>
                    <strong className="mono-num">{count}</strong>
                  </span>
                ),
              )}
            </div>
            <div style={{ fontSize: "12px", color: "var(--ink-secondary)" }}>
              Recent DEP Water &amp; Sewer Permits:{" "}
              <strong className="mono-num">{permitsCount}</strong> · {status("hphy-6g7m")}
              {dossier.nearest_outfall && (
                <>
                  {" "}
                  · Receiving water:{" "}
                  <strong>{dossier.nearest_outfall.receiving_water}</strong> (
                  <span className="mono-num">{dossier.nearest_outfall.unit_id}</span>)
                </>
              )}
            </div>
          </div>
        )}
      </section>

      {/* Bottom Aqua-Bordered Quick Ask DEP Bar */}
      <section className={styles.quickAskCard} aria-label="Quick Ask DEP">
        <form className={styles.quickAskForm} onSubmit={handleQuickSubmit}>
          <input
            type="text"
            className={styles.quickAskInput}
            value={quickInput}
            onChange={(e) => setQuickInput(e.target.value)}
            placeholder={strings.askPlaceholder}
            aria-label={strings.askPlaceholder}
          />
          <button
            type="submit"
            className={styles.quickAskSend}
            aria-label="Ask DEP"
          >
            <Send size={15} aria-hidden="true" />
          </button>
        </form>
        <div className={styles.quickChips}>
          <button
            type="button"
            className={styles.quickChip}
            onClick={() => onQuickAsk("Why did my estimated water bill jump?")}
          >
            Estimated bill?
          </button>
          <button
            type="button"
            className={styles.quickChip}
            onClick={() => onQuickAsk("What rain gardens are near me?")}
          >
            Rain garden near me?
          </button>
        </div>
      </section>
    </div>
  );
}
