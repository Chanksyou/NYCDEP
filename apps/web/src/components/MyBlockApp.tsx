"use client";

import { useEffect, useState } from "react";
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
import { TopBar } from "./TopBar";
import { TrustDrawer } from "./TrustDrawer";
import styles from "./MyBlockApp.module.css";

const INITIAL_PRESET =
  BOROUGH_PRESETS.find((p) => p.id === DEFAULT_PRESET_ID) ?? BOROUGH_PRESETS[0];

export function MyBlockApp() {
  const [dossier, setDossier] = useState<AddressDossier>(INITIAL_PRESET.dossier);
  const [searchQuery, setSearchQuery] = useState<string>(INITIAL_PRESET.query);
  const [dataMode, setDataMode] = useState<"live" | "fixture">("fixture");
  const [isLoading, setIsLoading] = useState(false);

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
      if (res.mode === "live") {
        setDataMode("live");
      }
    });
    return () => {
      active = false;
    };
  }, []);

  async function loadAddress(query: string, immediateFallback?: AddressDossier) {
    setSearchQuery(query);
    if (immediateFallback) {
      setDossier(immediateFallback);
    }
    setIsLoading(true);
    try {
      const res = await fetchAddressDossier(query);
      setDossier(res.data);
      setDataMode(res.mode);
    } finally {
      setIsLoading(false);
    }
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
          <AddressHero
            dossier={dossier}
            activeTab={activeTab}
            strings={strings}
            onChangeTab={setActiveTab}
          />

          {activeTab === "overview" && (
            <OverviewTab
              dossier={dossier}
              activeLayer={activeLayer}
              strings={strings}
              onSelectLayer={setActiveLayer}
              onQuickAsk={handleQuickAsk}
            />
          )}

          {activeTab === "eligibility" && <EligibilityTab dossier={dossier} />}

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
              {dataMode === "live" ? "Live API" : "Verified Fixture Mode"}
            </span>
          </footer>
        </div>

        {/* Right 60% Full-Bleed MapLibre Canvas */}
        <div
          className={`${styles.rightPanel} ${mobileView === "overview" ? styles.hiddenOnMobile : ""}`}
        >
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
