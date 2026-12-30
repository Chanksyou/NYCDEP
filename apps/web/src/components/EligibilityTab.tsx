"use client";

import { useState, type FormEvent } from "react";
import { Calculator, CheckCircle2, ExternalLink } from "lucide-react";
import type {
  AddressDossier,
  ComplianceDecision,
  EligibilityResult,
  Triage311Result,
} from "@contracts/schema";
import {
  checkAsbestos,
  checkHWAP,
  checkLeakForgiveness,
  checkTriage311,
  checkUSWR,
} from "@/lib/api";
import styles from "./EligibilityTab.module.css";

type ScreenerKey = "hwap" | "leak" | "asbestos" | "uswr" | "triage311";
type RuleVerdict = EligibilityResult | ComplianceDecision | Triage311Result;

interface EligibilityTabProps {
  dossier: AddressDossier;
  initialProgram?: ScreenerKey;
}

const SCREENERS: Array<{ id: ScreenerKey; label: string }> = [
  { id: "hwap", label: "HWAP ($191/yr)" },
  { id: "leak", label: "Leak Forgiveness" },
  { id: "asbestos", label: "Asbestos (ACP-5/7)" },
  { id: "uswr", label: "Stormwater (USWR)" },
  { id: "triage311", label: "Smart 311 Triage" },
];

export function EligibilityTab({ dossier, initialProgram = "hwap" }: EligibilityTabProps) {
  const defaultUnits =
    dossier.building.units_residential && dossier.building.units_residential > 0
      ? dossier.building.units_residential
      : 0;

  const [active, setActive] = useState<ScreenerKey>(initialProgram);
  const [busy, setBusy] = useState(false);
  const [verdict, setVerdict] = useState<RuleVerdict | null>(null);

  // HWAP state
  const [units, setUnits] = useState(defaultUnits);
  const [ownerOccupied, setOwnerOccupied] = useState(false);
  const [hasHeap, setHasHeap] = useState(false);
  const [hasSche, setHasSche] = useState(false);
  const [hasDhe, setHasDhe] = useState(false);
  const [hasVet, setHasVet] = useState(false);

  // Leak state
  const [suddenLeak, setSuddenLeak] = useState(false);
  const [repairedProof, setRepairedProof] = useState(false);
  const [exceedsNormal, setExceedsNormal] = useState(false);

  // Asbestos state
  const [pre1987, setPre1987] = useState((dossier.building.year_built ?? 1970) < 1987);
  const [willDisturb, setWillDisturb] = useState(true);
  const [linearFeet, setLinearFeet] = useState(18);
  const [squareFeet, setSquareFeet] = useState(8);

  // USWR state
  const [soilSqft, setSoilSqft] = useState(22000);
  const [imperviousSqft, setImperviousSqft] = useState(3500);

  // 311 Triage state
  const [issueCategory, setIssueCategory] = useState("Clogged catch basin / street flooding");
  const [isEmergency, setIsEmergency] = useState(false);

  async function handleRun(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    try {
      if (active === "hwap") {
        setVerdict(
          await checkHWAP({
            residential_units: units,
            owner_occupied_or_homeowner: ownerOccupied,
            has_heap_benefit: hasHeap,
            has_sche_exemption: hasSche,
            has_dhe_exemption: hasDhe,
            has_veterans_exemption: hasVet,
          }),
        );
      } else if (active === "leak") {
        setVerdict(
          await checkLeakForgiveness({
            sudden_unexpected_leak: suddenLeak,
            leak_repaired_with_proof: repairedProof,
            bill_exceeds_normal_usage: exceedsNormal,
          }),
        );
      } else if (active === "asbestos") {
        setVerdict(
          await checkAsbestos({
            building_built_before_1987: pre1987,
            will_disturb_acm: willDisturb,
            disturbed_linear_feet: linearFeet,
            disturbed_square_feet: squareFeet,
          }),
        );
      } else if (active === "uswr") {
        setVerdict(
          await checkUSWR({
            soil_disturbance_sqft: soilSqft,
            new_impervious_sqft: imperviousSqft,
          }),
        );
      } else {
        setVerdict(
          await checkTriage311({
            issue_category: issueCategory,
            borough: dossier.address.borough,
            is_emergency_flood_or_main_break: isEmergency,
          }),
        );
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className={styles.stack}>
      <div className={styles.pillBar} role="tablist" aria-label="Deterministic DEP rule screeners">
        {SCREENERS.map((s) => (
          <button
            key={s.id}
            type="button"
            role="tab"
            disabled={busy}
            aria-selected={active === s.id}
            className={`${styles.screenerPill} ${active === s.id ? styles.screenerPillActive : ""}`}
            onClick={() => {
              setActive(s.id);
              setVerdict(null);
            }}
          >
            {s.label}
          </button>
        ))}
      </div>

      <form className={styles.formCard} onSubmit={handleRun} onChange={() => setVerdict(null)}>
        <div className={styles.formHeader}>
          <h2 className={styles.formTitle}>
            {SCREENERS.find((s) => s.id === active)?.label}
          </h2>
          <span className={styles.deterministicTag}>100% Deterministic · Zero AI</span>
        </div>

        {active === "hwap" && (
          <>
            <div className={styles.fieldRow}>
              <label htmlFor="hwap-units" className={styles.label}>
                Residential units in property (1–4 required)
              </label>
              <input
                id="hwap-units"
                type="number"
                min={1}
                required
                className={`${styles.input} mono-num`}
                value={units || ""}
                onChange={(e) => setUnits(Number(e.target.value))}
              />
            </div>
            <div className={styles.checkboxGrid}>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={ownerOccupied}
                  onChange={(e) => setOwnerOccupied(e.target.checked)}
                />
                <span>Homeowner</span>
              </label>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={hasHeap}
                  onChange={(e) => setHasHeap(e.target.checked)}
                />
                <span>HEAP Benefit</span>
              </label>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={hasSche}
                  onChange={(e) => setHasSche(e.target.checked)}
                />
                <span>SCHE Exemption</span>
              </label>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={hasDhe}
                  onChange={(e) => setHasDhe(e.target.checked)}
                />
                <span>DHE Exemption</span>
              </label>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={hasVet}
                  onChange={(e) => setHasVet(e.target.checked)}
                />
                <span>Veterans Exemption</span>
              </label>
            </div>
          </>
        )}

        {active === "leak" && (
          <div className={styles.checkboxGrid}>
            <label className={styles.checkboxCard}>
              <input
                type="checkbox"
                checked={suddenLeak}
                onChange={(e) => setSuddenLeak(e.target.checked)}
              />
              <span>I noticed a sudden leak</span>
            </label>
            <label className={styles.checkboxCard}>
              <input
                type="checkbox"
                checked={repairedProof}
                onChange={(e) => setRepairedProof(e.target.checked)}
              />
              <span>I have proof of repair</span>
            </label>
            <label className={styles.checkboxCard}>
              <input
                type="checkbox"
                checked={exceedsNormal}
                onChange={(e) => setExceedsNormal(e.target.checked)}
              />
              <span>My water use increased</span>
            </label>
          </div>
        )}

        {active === "asbestos" && (
          <>
            <div className={styles.checkboxGrid}>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={pre1987}
                  onChange={(e) => setPre1987(e.target.checked)}
                />
                <span>Built before Apr 1, 1987</span>
              </label>
              <label className={styles.checkboxCard}>
                <input
                  type="checkbox"
                  checked={willDisturb}
                  onChange={(e) => setWillDisturb(e.target.checked)}
                />
                <span>Will disturb ACM</span>
              </label>
            </div>
            <div className={styles.checkboxGrid}>
              <div className={styles.fieldRow}>
                <label htmlFor="acm-lf" className={styles.label}>
                  Linear feet (ACP-7 &gt; 25 LF)
                </label>
                <input
                  id="acm-lf"
                  type="number"
                  min={0}
                  className={`${styles.input} mono-num`}
                  value={linearFeet}
                  onChange={(e) => setLinearFeet(Number(e.target.value))}
                />
              </div>
              <div className={styles.fieldRow}>
                <label htmlFor="acm-sf" className={styles.label}>
                  Square feet (ACP-7 &gt; 10 SF)
                </label>
                <input
                  id="acm-sf"
                  type="number"
                  min={0}
                  className={`${styles.input} mono-num`}
                  value={squareFeet}
                  onChange={(e) => setSquareFeet(Number(e.target.value))}
                />
              </div>
            </div>
          </>
        )}

        {active === "uswr" && (
          <div className={styles.checkboxGrid}>
            <div className={styles.fieldRow}>
              <label htmlFor="uswr-soil" className={styles.label}>
                Soil disturbance (sq ft)
              </label>
              <input
                id="uswr-soil"
                type="number"
                min={0}
                step={500}
                className={`${styles.input} mono-num`}
                value={soilSqft}
                onChange={(e) => setSoilSqft(Number(e.target.value))}
              />
            </div>
            <div className={styles.fieldRow}>
              <label htmlFor="uswr-imp" className={styles.label}>
                New impervious area (sq ft)
              </label>
              <input
                id="uswr-imp"
                type="number"
                min={0}
                step={500}
                className={`${styles.input} mono-num`}
                value={imperviousSqft}
                onChange={(e) => setImperviousSqft(Number(e.target.value))}
              />
            </div>
          </div>
        )}

        {active === "triage311" && (
          <>
            <div className={styles.fieldRow}>
              <label htmlFor="triage-issue" className={styles.label}>
                Select civic issue
              </label>
              <select
                id="triage-issue"
                className={styles.select}
                value={issueCategory}
                onChange={(e) => setIssueCategory(e.target.value)}
              >
                <option value="Clogged catch basin / street flooding">
                  Clogged catch basin / street flooding
                </option>
                <option value="Water main break / gushing street water">
                  Water main break / gushing street water
                </option>
                <option value="Commercial truck or bus idling">
                  Commercial truck or bus idling (&gt; 3 min)
                </option>
                <option value="Construction or commercial HVAC noise">
                  Construction or commercial HVAC noise
                </option>
                <option value="Residential neighbor noise / loud music">
                  Residential neighbor noise / loud music
                </option>
              </select>
            </div>
            <label className={styles.checkboxCard}>
              <input
                type="checkbox"
                checked={isEmergency}
                onChange={(e) => setIsEmergency(e.target.checked)}
              />
              <span>Active flooding or water main break emergency</span>
            </label>
          </>
        )}

        <button type="submit" className={styles.submitButton} disabled={busy}>
          <Calculator size={15} aria-hidden="true" />
          <span>{busy ? "Checking rule…" : "Run Deterministic Check"}</span>
        </button>
      </form>

      {verdict && <VerdictDisplay verdict={verdict} />}
    </div>
  );
}

function VerdictDisplay({ verdict }: { verdict: RuleVerdict }) {
  if ("outcome" in verdict) {
    const isPositive = verdict.outcome === "likely_eligible";
    const outcomeBadge =
      verdict.outcome === "likely_eligible"
        ? "Likely Eligible"
        : verdict.outcome === "not_eligible"
          ? "Not Eligible"
          : "Needs Verification";

    return (
      <section
        className={`${styles.verdictCard} ${isPositive ? styles.verdictPositive : styles.verdictWarning}`}
        aria-live="polite"
      >
        <div className={styles.verdictTop}>
          <h3 className={styles.verdictHeadline}>
            {verdict.estimated_benefit ? `${verdict.estimated_benefit} · ` : ""}
            {outcomeBadge}
          </h3>
          <span className={styles.ruleStamp}>[{verdict.rule_id}]</span>
        </div>
        <p className={styles.verdictSummary}>{verdict.summary}</p>
        {verdict.next_steps && verdict.next_steps.length > 0 && (
          <ol className={styles.stepsList}>
            {verdict.next_steps.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ol>
        )}
        <CitationLinks citations={verdict.citations} />
      </section>
    );
  }

  if ("required_filing" in verdict) {
    const isAction = verdict.required_filing.includes("Required");
    return (
      <section
        className={`${styles.verdictCard} ${isAction ? styles.verdictWarning : styles.verdictPositive}`}
        aria-live="polite"
      >
        <div className={styles.verdictTop}>
          <h3 className={styles.verdictHeadline}>{verdict.required_filing}</h3>
          <span className={styles.ruleStamp}>[{verdict.rule_id}]</span>
        </div>
        <p className={styles.verdictSummary}>{verdict.summary}</p>
        {verdict.thresholds_applied && (
          <div className={styles.thresholdRow}>
            {Object.entries(verdict.thresholds_applied).map(([k, v]) => (
              <span key={k} className={styles.thresholdChip}>
                <CheckCircle2 size={13} aria-hidden="true" />
                <span>{v}</span>
              </span>
            ))}
          </div>
        )}
        {verdict.next_steps && verdict.next_steps.length > 0 && (
          <ol className={styles.stepsList}>
            {verdict.next_steps.map((step, i) => (
              <li key={i}>{step}</li>
            ))}
          </ol>
        )}
        <CitationLinks citations={verdict.citations} />
      </section>
    );
  }

  const isOtherAgency = verdict.responsible_agency.includes("NOT NYC DEP");
  return (
    <section
      className={`${styles.verdictCard} ${isOtherAgency ? styles.verdictWarning : styles.verdictNeutral}`}
      aria-live="polite"
    >
      <div className={styles.verdictTop}>
        <h3 className={styles.verdictHeadline}>
          {verdict.responsible_agency}
          {verdict.dep_bureau ? ` · ${verdict.dep_bureau}` : ""}
        </h3>
        <span className={styles.ruleStamp}>[{verdict.rule_id}]</span>
      </div>
      <div className={styles.thresholdRow}>
        <span className={styles.thresholdChip}>{verdict.channel_name}</span>
        <span className={styles.thresholdChip}>{verdict.urgency}</span>
      </div>
      <p className={styles.verdictSummary}>{verdict.summary}</p>
      <div className={styles.citationRow}>
        <a
          href={verdict.action_url}
          target="_blank"
          rel="noopener noreferrer"
          className={styles.citationLink}
        >
          <span>Open Official Portal</span>
          <ExternalLink size={13} aria-hidden="true" />
        </a>
      </div>
    </section>
  );
}

function CitationLinks({
  citations,
}: {
  citations?: EligibilityResult["citations"];
}) {
  if (!citations || citations.length === 0) return null;
  return (
    <div className={styles.citationRow}>
      {citations.map((c) => (
        <a
          key={c.citation_id}
          href={c.url}
          target="_blank"
          rel="noopener noreferrer"
          className={styles.citationLink}
        >
          <span>{c.title}</span>
          <ExternalLink size={12} aria-hidden="true" />
        </a>
      ))}
    </div>
  );
}
