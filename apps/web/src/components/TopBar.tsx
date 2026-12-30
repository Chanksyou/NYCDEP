"use client";

import { useState, type FormEvent } from "react";
import { ChevronDown, Globe, Search, ShieldCheck } from "lucide-react";
import type { Borough, LanguageCode } from "@contracts/schema";
import { BOROUGH_PRESETS, type BoroughPreset } from "@/lib/fixtures";
import { LL30_LANGUAGES, type UiStrings } from "@/lib/i18n";
import styles from "./TopBar.module.css";

interface TopBarProps {
  activeBorough: Borough;
  searchQuery: string;
  language: LanguageCode;
  strings: UiStrings;
  isLoading: boolean;
  onSelectPreset: (preset: BoroughPreset) => void;
  onSubmitSearch: (query: string) => void;
  onChangeLanguage: (lang: LanguageCode) => void;
  onOpenTrustDrawer: () => void;
}

export function TopBar({
  activeBorough,
  searchQuery,
  language,
  strings,
  isLoading,
  onSelectPreset,
  onSubmitSearch,
  onChangeLanguage,
  onOpenTrustDrawer,
}: TopBarProps) {
  const [inputValue, setInputValue] = useState(searchQuery);
  const [showSuggestions, setShowSuggestions] = useState(false);

  const filteredPresets = BOROUGH_PRESETS.filter((p) => {
    const q = inputValue.trim().toLowerCase();
    if (!q) return true;
    return (
      p.query.toLowerCase().includes(q) ||
      p.borough.toLowerCase().includes(q) ||
      p.neighborhood.toLowerCase().includes(q)
    );
  });

  function handleFormSubmit(e: FormEvent) {
    e.preventDefault();
    if (!inputValue.trim()) return;
    setShowSuggestions(false);
    onSubmitSearch(inputValue.trim());
  }

  function handlePickPreset(preset: BoroughPreset) {
    setInputValue(preset.query);
    setShowSuggestions(false);
    onSelectPreset(preset);
  }

  return (
    <header className={styles.header}>
      <div className={styles.inner}>
        <div
          className={styles.brandGroup}
          title="Independent Civic Prototype — Not an official NYC DEP website"
        >
          <div className={styles.logoMark} aria-hidden="true">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path
                d="M12 2.5C12 2.5 5.5 10.1 5.5 14.8C5.5 18.5 8.4 21.5 12 21.5C15.6 21.5 18.5 18.5 18.5 14.8C18.5 10.1 12 2.5 12 2.5Z"
                fill="#00A5CF"
                stroke="#E0F5FB"
                strokeWidth="1.6"
              />
              <path
                d="M9.5 15.2C9.5 16.9 10.6 18.1 12.2 18.4"
                stroke="#FFFFFF"
                strokeWidth="1.6"
                strokeLinecap="round"
              />
            </svg>
          </div>
          <div className={styles.brandText}>
            <span className={styles.brandName}>MyBlock DEP</span>
            <span className={styles.brandDisclosure}>
              {strings.prototypeNotice}
            </span>
          </div>
        </div>

        <div className={styles.searchWrap}>
          <form
            className={styles.searchForm}
            onSubmit={handleFormSubmit}
            role="search"
            aria-label="NYC address lookup"
          >
            <Search size={15} className={styles.searchIcon} aria-hidden="true" />
            <input
              type="search"
              className={styles.searchInput}
              value={inputValue}
              onChange={(e) => {
                setInputValue(e.target.value);
                setShowSuggestions(true);
              }}
              onFocus={() => setShowSuggestions(true)}
              onBlur={() => setTimeout(() => setShowSuggestions(false), 160)}
              placeholder={strings.searchPlaceholder}
              aria-label={strings.searchPlaceholder}
              autoComplete="off"
            />
            <button
              type="submit"
              className={styles.searchSubmit}
              disabled={isLoading}
            >
              {isLoading ? "…" : "Go"}
            </button>
          </form>

          {showSuggestions && filteredPresets.length > 0 && (
            <ul
              className={styles.suggestions}
              role="listbox"
              aria-label="Suggested NYC addresses"
            >
              {filteredPresets.map((preset) => (
                <li key={preset.id} role="option" aria-selected={activeBorough === preset.borough}>
                  <button
                    type="button"
                    className={styles.suggestionItem}
                    onMouseDown={(e) => {
                      e.preventDefault();
                      handlePickPreset(preset);
                    }}
                  >
                    <span className={styles.suggestionPrimary}>{preset.query}</span>
                    <span className={styles.suggestionSecondary}>
                      {preset.neighborhood} · {preset.borough}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <nav className={styles.boroughNav} aria-label="5-Borough quick switcher">
          {BOROUGH_PRESETS.map((preset) => {
            const isActive = preset.borough === activeBorough;
            return (
              <button
                key={preset.id}
                type="button"
                className={`${styles.boroughPill} ${isActive ? styles.boroughPillActive : ""}`}
                aria-pressed={isActive}
                onClick={() => handlePickPreset(preset)}
              >
                {preset.shortLabel}
              </button>
            );
          })}
        </nav>

        <div className={styles.actions}>
          <label className={styles.langWrap}>
            <span className="sr-only">Local Law 30 Language</span>
            <Globe size={14} className={styles.langIcon} aria-hidden="true" />
            <select
              className={styles.langSelect}
              aria-label="Select Local Law 30 language"
              value={language}
              onChange={(e) => onChangeLanguage(e.target.value as LanguageCode)}
            >
              {LL30_LANGUAGES.map((opt) => (
                <option key={opt.code} value={opt.code}>
                  {opt.shortLabel} — {opt.nativeName}
                </option>
              ))}
            </select>
            <ChevronDown size={13} className={styles.langChevron} aria-hidden="true" />
          </label>

          <button
            type="button"
            className={styles.trustButton}
            onClick={onOpenTrustDrawer}
          >
            <span className={styles.trustDot} aria-hidden="true" />
            <ShieldCheck size={14} aria-hidden="true" />
            <span>{strings.trustButton}</span>
          </button>
        </div>
      </div>
    </header>
  );
}
