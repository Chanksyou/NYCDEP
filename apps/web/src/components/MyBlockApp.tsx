"use client";

import { useEffect, useRef, useState } from "react";
import { LayoutList, Map as MapIcon } from "lucide-react";
import type {
  AddressDossier,
  LL35ModelCard,
  LanguageCode,
} from "@contracts/schema";
import { fetchAddressDossier, fetchLL35Card } from "@/lib/api";
import {
  BOROUGH_PRESETS,
  DEFAULT_PRESET_ID,
  FALLBACK_LL35_MODEL_CARD,
  type BoroughPreset,
} from "@/lib/fixtures";
import { getLanguageMeta, getUiStrings } from "@/lib/i18n";
import { AddressHero, type PanelTab } from "./AddressHero";
import { AskDepTab } from "./AskDepTab";
import { EligibilityTab } from "./EligibilityTab";
import { MapPanel } from "./MapPanel";
import { OverviewTab, type MapAssetLayer } from "./OverviewTab";
import { ResidentActions, type Action } from "./ResidentActions";
import { WaterGuide } from "./WaterGuide";
import { sourceLabel } from "@/lib/sourceStatus";
import { TopBar } from "./TopBar";
import { TrustDrawer } from "./TrustDrawer";
import styles from "./MyBlockApp.module.css";

const INITIAL_PRESET =
  BOROUGH_PRESETS.find((p) => p.id === DEFAULT_PRESET_ID) ?? BOROUGH_PRESETS[0];

export function MyBlockApp() {
  const [dossier, setDossier] = useState<AddressDossier>(INITIAL_PRESET.dossier);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [dataMode, setDataMode] = useState<"live" | "fixture">("fixture");
  const [isLoading, setIsLoading] = useState(false);

  const request = useRef(0);
  const [lookupFailed, setLookupFailed] = useState(false);
  const [action, setAction] = useState<Action | null>(null);
  const demo = dataMode === "fixture";
  const incomplete = dossier.sources?.some(s => ["unavailable","degraded"].includes(s.status));
  const [activeTab, setActiveTab] = useState<PanelTab>("overview");
  const [activeLayer, setActiveLayer] = useState<MapAssetLayer>("all");
  const [mobileView, setMobileView] = useState<"overview" | "map">("overview");
  const [language, setLanguage] = useState<LanguageCode>("en");
  const [pendingQuestion, setPendingQuestion] = useState<string | null>(null);

  const [trustOpen, setTrustOpen] = useState(false);
  const [ll35Card, setLl35Card] = useState<LL35ModelCard>(FALLBACK_LL35_MODEL_CARD);

  const langMeta = getLanguageMeta(language);
  const strings = getUiStrings(language);

  // Sync <html dir="rtl"|"ltr" lang="..."> for Local Law 30 Arabic/Urdu support
  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.dir = langMeta.dir;
      document.documentElement.lang = langMeta.code;
    }
  }, [langMeta.code, langMeta.dir]);

  // Fetch live LL35 card in background if FastAPI backend is reachable
  useEffect(() => {
    let active = true;
    void fetchLL35Card().then((res) => {
      if (!active) return;
      setLl35Card(res.data);

    });
    return () => {
      active = false;
    };
  }, []);

  async function loadAddress(query: string, immediateFallback?: AddressDossier) {
    const id = ++request.current;
    setSearchQuery(query);
    setMobileView("overview");
    setLookupFailed(false);
    setIsLoading(true);
    try {
      const res = await fetchAddressDossier(query);
      if (request.current !== id) return;
      setDossier(res.data);
      setDataMode(res.mode);
    } catch {
      if (request.current !== id) return;
      if (immediateFallback) {
        setDossier(immediateFallback);
        setDataMode("fixture");
      } else {
        setLookupFailed(true);
        return;
      }
    } finally {
      if (request.current === id) setIsLoading(false);
    }
    setAction(null);
    setPendingQuestion(null);
    setActiveTab("overview");
  }

  function choose(next: Action) {
    setAction(next);
    if (next === "leak" || next === "triage311") setActiveTab("eligibility");
    if (next === "flood") setActiveLayer("floodnet");
  }

  function handleSelectPreset(preset: BoroughPreset) {
    setActiveLayer("all");
    void loadAddress(preset.query, preset.dossier);
  }

  function handleSubmitSearch(query: string) {
    setActiveLayer("all");
    void loadAddress(query);
  }

  function handleQuickAsk(question: string) {
    setPendingQuestion(question);
    setActiveTab("ask");
    setMobileView("overview");
  }

  return (
    <div className={styles.shell} dir={langMeta.dir}>
      <TopBar
        activeBorough={dossier.address.borough}
        searchQuery={searchQuery}
        language={language}
        strings={strings}
        isLoading={isLoading}
        onSelectPreset={handleSelectPreset}
        onSubmitSearch={handleSubmitSearch}
        onChangeLanguage={setLanguage}
        onOpenTrustDrawer={() => setTrustOpen(true)}
      />

      <main className={styles.workspace}>
        {/* Left 40% Airy Panel */}
        <div
          className={`${styles.leftPanel} ${mobileView === "map" ? styles.hiddenOnMobile : ""}`}
        >
          <div role="status" className={styles.notice} data-demo={demo || lookupFailed}>
            {isLoading ? "Looking up your address…" : lookupFailed ?
              "Address unavailable. Check the street and borough or try again. Previous result shown below. " : ""}
            {demo ? "Demonstration · Enter your NYC address for local records." :
              incomplete ? "Some records are delayed or unavailable. Check Trust & Data." :
              "Public records · Check retrieval dates in Trust & Data."}
          </div>
          <AddressHero
            dossier={dossier}
            activeTab={activeTab}
            strings={strings}
            onChangeTab={tab => { setAction(null); setActiveTab(tab); }}
          />

          {activeTab === "overview" && !action &&
            <ResidentActions language={language} choose={choose} />}
          {action && activeTab !== "ask" && <button className={styles.back}
            onClick={() => {setAction(null); setActiveLayer("all"); setActiveTab("overview");}}>
            Back to neighborhood overview
          </button>}
          {activeTab === "overview" && action === "water" &&
            <WaterGuide key={dossier.address.normalized_label} dossier={dossier} demo={demo} />}
          {activeTab === "overview" && action === "flood" &&
            <section className={styles.notice}>
              <h2>Nearby flood history</h2>
              <p>Past events at individual sensors cannot tell you whether a street or basement is safe now.</p>
              {dossier.flood_sensors?.length ? dossier.flood_sensors.slice(0,4).map(sensor =>
                <p key={sensor.sensor_name}><strong>{sensor.sensor_name}</strong> · {Math.round(sensor.distance_meters)} m
                  <br />Last event {sensor.last_event_date ?? "unavailable"} · Maximum depth {sensor.max_depth_inches == null ? "unavailable" : sensor.max_depth_inches + " in"}
                </p>) : <p>No nearby sensor records available.</p>}
              FloodNet events · {sourceLabel(dossier, "aq7i-eu5q")}
            </section>}
          {activeTab === "overview" && action !== "water" && (
            <OverviewTab
              dossier={dossier}
              activeLayer={activeLayer}
              strings={strings}
              onSelectLayer={setActiveLayer}
              onQuickAsk={handleQuickAsk}
            />
          )}

          {activeTab === "eligibility" && <EligibilityTab key={action} dossier={dossier} initialProgram={action === "leak" || action === "triage311" ? action : undefined} />}

          {activeTab === "ask" && (
            <AskDepTab
              dossier={dossier}
              language={language}
              strings={strings}
              pendingQuestion={pendingQuestion}
              onConsumedPendingQuestion={() => setPendingQuestion(null)}
            />
          )}

          <footer className={styles.footerNote}>
            <span>Independent Civic Prototype — Not an official NYC DEP website.</span>
            <span className="mono-num">
              {dataMode === "live" ? "Address records" : "Demonstration"}
            </span>
          </footer>
        </div>

        {/* Right 60% Full-Bleed MapLibre Canvas */}
        <div
          className={`${styles.rightPanel} ${mobileView === "overview" ? styles.hiddenOnMobile : ""}`}
        >
          {(demo || lookupFailed || isLoading) && <span className={styles.mapNotice}>
            {demo ? "Demonstration map" : "Previous address"}
          </span>}
          <MapPanel
            dossier={dossier}
            activeLayer={activeLayer}
            onSelectLayer={setActiveLayer}
          />
        </div>
      </main>

      {/* Mobile (<768px) Sticky Bottom Overview / Map Segmented Pill Toggle */}
      <div className={styles.mobileToggleBar} role="group" aria-label="Mobile view switcher">
        <button
          type="button"
          className={`${styles.mobileToggleBtn} ${mobileView === "overview" ? styles.mobileToggleBtnActive : ""}`}
          aria-pressed={mobileView === "overview"}
          onClick={() => setMobileView("overview")}
        >
          <LayoutList size={15} aria-hidden="true" />
          <span>{strings.mobileOverview}</span>
        </button>
        <button
          type="button"
          className={`${styles.mobileToggleBtn} ${mobileView === "map" ? styles.mobileToggleBtnActive : ""}`}
          aria-pressed={mobileView === "map"}
          onClick={() => setMobileView("map")}
        >
          <MapIcon size={15} aria-hidden="true" />
          <span>{strings.mobileMap}</span>
        </button>
      </div>

      <TrustDrawer
        open={trustOpen}
        card={ll35Card}
        sources={dossier.sources ?? []}
        dataMode={dataMode}
        onClose={() => setTrustOpen(false)}
      />
    </div>
  );
}
