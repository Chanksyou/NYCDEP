"use client";

import { useState } from "react";
import {
  ChevronDown,
  ChevronUp,
  ClipboardCheck,
  Droplets,
  Leaf,
  MessageSquareText,
} from "lucide-react";
import type { AddressDossier } from "@contracts/schema";
import { formatDistance, formatStreetTitle } from "@/lib/format";
import type { UiStrings } from "@/lib/i18n";
import styles from "./AddressHero.module.css";

export type PanelTab = "overview" | "eligibility" | "ask";

interface AddressHeroProps {
  dossier: AddressDossier;
  activeTab: PanelTab;
  strings: UiStrings;
  onChangeTab: (tab: PanelTab) => void;
}

export function AddressHero({
  dossier,
  activeTab,
  strings,
  onChangeTab,
}: AddressHeroProps) {
  const [detailsOpen, setDetailsOpen] = useState(false);

  const streetTitle = formatStreetTitle(dossier.address.normalized_label);
  const neighborhood = dossier.address.community_district
    ? `${dossier.address.community_district} · ${dossier.address.borough}`
    : dossier.address.borough;

  return (
    <section className={styles.card} aria-label="Selected NYC address summary">
      {/* Delicate translucent layered SVG water-wave flourish */}
      <svg
        className={styles.waveFlourish}
        viewBox="0 0 180 120"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="M28 0C52 24 72 34 106 32C140 30 158 14 180 20V0H28Z"
          fill="#E0F5FB"
        />
        <path
          d="M52 0C76 34 108 50 144 46C162 44 172 39 180 35V0H52Z"
          fill="#7CC8E6"
          fillOpacity="0.24"
        />
        <path
          d="M90 0C106 24 134 38 180 30V0H90Z"
          fill="#00A5CF"
          fillOpacity="0.14"
        />
      </svg>

      <div className={styles.headerRow}>
        <div className={styles.titleLine}>
          <h1 className={styles.title}>{streetTitle}</h1>
          {dossier.building.ejnyc_priority_area && (
            <span className={styles.ejnycPill}>
              <Leaf size={12} aria-hidden="true" />
              {strings.ejnycBadge}
            </span>
          )}
        </div>

        <div className={styles.subtitleRow}>
          <span>
            {neighborhood}
            {dossier.address.zip_code ? ` · ${dossier.address.zip_code}` : ""}
          </span>

          <button
            type="button"
            className={styles.detailsToggle}
            aria-expanded={detailsOpen}
            onClick={() => setDetailsOpen((v) => !v)}
          >
            <span>{strings.buildingDetails}</span>
            {detailsOpen ? (
              <ChevronUp size={13} aria-hidden="true" />
            ) : (
              <ChevronDown size={13} aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {detailsOpen && (
        <dl className={styles.detailsGrid}>
          <div className={styles.detailItem}>
            <dt className={styles.detailLabel}>BBL / Parcel</dt>
            <dd className={`${styles.detailValue} mono-num`}>
              {dossier.address.bbl}
            </dd>
          </div>
          <div className={styles.detailItem}>
            <dt className={styles.detailLabel}>BIN</dt>
            <dd className={`${styles.detailValue} mono-num`}>
              {dossier.address.bin ?? "—"}
            </dd>
          </div>
          <div className={styles.detailItem}>
            <dt className={styles.detailLabel}>Year Built</dt>
            <dd className={`${styles.detailValue} mono-num`}>
              {dossier.building.year_built ?? "—"}
              {dossier.building.pre_1961_lead_era ? " (Pre-1961 era)" : ""}
            </dd>
          </div>
          <div className={styles.detailItem}>
            <dt className={styles.detailLabel}>Class · Units</dt>
            <dd className={`${styles.detailValue} mono-num`}>
              {dossier.building.building_class ?? "—"} ·{" "}
              {dossier.building.units_residential ?? 0} res
            </dd>
          </div>
          {dossier.nearest_outfall && (
            <div className={styles.detailItem}>
              <dt className={styles.detailLabel}>Nearest Outfall</dt>
              <dd className={styles.detailValue}>
                <span className="mono-num">{dossier.nearest_outfall.unit_id}</span>{" "}
                ({dossier.nearest_outfall.receiving_water ?? "Waterway"} ·{" "}
                {formatDistance(dossier.nearest_outfall.distance_meters)})
              </dd>
            </div>
          )}
          <div className={styles.detailItem}>
            <dt className={styles.detailLabel}>Lead Record Source</dt>
            <dd className={styles.detailValue}>
              {dossier.lead_service_line.record_type ?? "NYC DEP Records"}
            </dd>
          </div>
        </dl>
      )}

      <div className={styles.tabList} role="tablist" aria-label="Dossier views">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "overview"}
          className={`${styles.tabButton} ${activeTab === "overview" ? styles.tabButtonActive : ""}`}
          onClick={() => onChangeTab("overview")}
        >
          <Droplets size={15} aria-hidden="true" />
          <span>{strings.tabOverview}</span>
        </button>

        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "eligibility"}
          className={`${styles.tabButton} ${activeTab === "eligibility" ? styles.tabButtonActive : ""}`}
          onClick={() => onChangeTab("eligibility")}
        >
          <ClipboardCheck size={15} aria-hidden="true" />
          <span>{strings.tabEligibility}</span>
        </button>

        <button
          type="button"
          role="tab"
          aria-selected={activeTab === "ask"}
          className={`${styles.tabButton} ${activeTab === "ask" ? styles.tabButtonActive : ""}`}
          onClick={() => onChangeTab("ask")}
        >
          <MessageSquareText size={15} aria-hidden="true" />
          <span>{strings.tabAskDep}</span>
        </button>
      </div>
    </section>
  );
}
