"use client";

import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  BookOpenCheck,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  Lock,
  Send,
} from "lucide-react";
import type {
  AddressDossier,
  Citation,
  CitedAnswer,
  LanguageCode,
} from "@contracts/schema";
import { askDEP } from "@/lib/api";
import type { UiStrings } from "@/lib/i18n";
import styles from "./AskDepTab.module.css";

interface AskDepTabProps {
  dossier: AddressDossier;
  language: LanguageCode;
  strings: UiStrings;
  pendingQuestion: string | null;
  onConsumedPendingQuestion: () => void;
}

const SUGGESTED_QUESTIONS = [
  "Why did my estimated water bill jump?",
  "Am I eligible for HWAP ($191 credit)?",
  "Can I get free lead pipe replacement?",
  "Neighbor playing loud music at 2am",
];

export function AskDepTab({
  dossier,
  language,
  strings,
  pendingQuestion,
  onConsumedPendingQuestion,
}: AskDepTabProps) {
  const [question, setQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<CitedAnswer | null>(null);
  const [activeCitation, setActiveCitation] = useState<Citation | null>(null);
  const [showFullDetails, setShowFullDetails] = useState(false);

  const submitQuestion = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed) return;
      setQuestion(trimmed);
      setLoading(true);
      setActiveCitation(null);
      setShowFullDetails(false);
      try {
        const res = await askDEP(
          { question: trimmed, bbl: dossier.address.bbl, language },
          dossier,
        );
        setResponse(res);
      } finally {
        setLoading(false);
      }
    },
    [dossier, language],
  );

  useEffect(() => {
    if (pendingQuestion) {
      void submitQuestion(pendingQuestion);
      onConsumedPendingQuestion();
    }
  }, [pendingQuestion, submitQuestion, onConsumedPendingQuestion]);

  function handleFormSubmit(e: FormEvent) {
    e.preventDefault();
    void submitQuestion(question);
  }

  return (
    <div className={styles.stack}>
      <section className={styles.promptCard} aria-label="Ask NYC DEP citation-locked assistant">
        <div className={styles.promptHeader}>
          <h2 className={styles.promptTitle}>Citation-Locked DEP Guidance</h2>
          <span className={styles.lockedBadge}>
            <Lock size={11} aria-hidden="true" />
            Verified Citations Only
          </span>
        </div>

        <form className={styles.inputForm} onSubmit={handleFormSubmit}>
          <input
            type="text"
            className={styles.input}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={strings.askPlaceholder}
            aria-label={strings.askPlaceholder}
          />
          <button type="submit" className={styles.sendBtn} disabled={loading}>
            <Send size={14} aria-hidden="true" />
            <span>{loading ? "…" : "Ask"}</span>
          </button>
        </form>

        <div className={styles.chipRow}>
          {SUGGESTED_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              className={styles.chip}
              onClick={() => void submitQuestion(q)}
            >
              {q}
            </button>
          ))}
        </div>
      </section>

      {response && (
        <>
          {/* Agency Boundary Refusal Banner */}
          {response.refusal_triggered && (
            <section
              className={styles.refusalBanner}
              role="alert"
              aria-label="Agency Boundary Notice"
            >
              <div className={styles.refusalTop}>
                <AlertTriangle size={17} aria-hidden="true" />
                <span>Outside NYC DEP Jurisdiction — Agency Boundary Refusal</span>
              </div>
              <p className={styles.refusalText}>
                {response.refusal_reason || response.answer}
              </p>
              <a
                href="https://portal.311.nyc.gov/"
                target="_blank"
                rel="noopener noreferrer"
                className={styles.handoffLink}
              >
                <span>Route to Responsible NYC Agency via 311</span>
                <ExternalLink size={13} aria-hidden="true" />
              </a>
            </section>
          )}

          {/* Deterministic Rule Verdict Card (Separated from AI Guidance) */}
          {response.deterministic_rules_invoked &&
            response.deterministic_rules_invoked.length > 0 && (
              <section
                className={styles.ruleCard}
                aria-label="Deterministic Policy Rule Verdict"
              >
                {response.deterministic_rules_invoked.map((rule, idx) => {
                  const title =
                    "program_name" in rule
                      ? `${rule.program_name}${rule.estimated_benefit ? ` · ${rule.estimated_benefit}` : ""}`
                      : "required_filing" in rule
                        ? rule.required_filing
                        : `${rule.responsible_agency} · ${rule.channel_name}`;

                  return (
                    <div key={`${rule.rule_id}-${idx}`}>
                      <div className={styles.ruleHeader}>
                        <span className={styles.ruleHeading}>{title}</span>
                        <span className={styles.rulePill}>[{rule.rule_id}]</span>
                      </div>
                      <p className={styles.answerBody} style={{ marginTop: 4 }}>
                        {rule.summary}
                      </p>
                    </div>
                  );
                })}
              </section>
            )}

          {/* Cited DEP Guidance */}
          {!response.refusal_triggered && (
            <section className={styles.answerCard} aria-live="polite">
              <div className={styles.answerLabelRow}>
                <span className={styles.answerLabel}>Cited DEP Guidance</span>
                <span className="mono-num" style={{ fontSize: 11, color: "var(--ink-secondary)" }}>
                  Confidence {Math.round(response.confidence_score * 100)}%
                </span>
              </div>

              <p className={styles.answerBody}>{response.answer}</p>

              {response.citations && response.citations.length > 0 && (
                <div className={styles.citationsRow} aria-label="Verified citations">
                  {response.citations.map((cit) => {
                    const isSelected = activeCitation?.citation_id === cit.citation_id;
                    return (
                      <button
                        key={cit.citation_id}
                        type="button"
                        className={`${styles.citationPill} ${isSelected ? styles.citationPillActive : ""}`}
                        aria-expanded={isSelected}
                        onClick={() =>
                          setActiveCitation(isSelected ? null : cit)
                        }
                      >
                        <BookOpenCheck size={12} aria-hidden="true" />
                        <span>[{cit.citation_id}]</span>
                      </button>
                    );
                  })}
                </div>
              )}

              {/* Inline Citation Inspector */}
              {activeCitation && (
                <div className={styles.inspector} role="region" aria-label="Citation Inspector">
                  <div className={styles.inspectorTitle}>{activeCitation.title}</div>
                  <div className={styles.inspectorMeta}>
                    Type: <strong className="mono-num">{activeCitation.citation_type}</strong>
                    {activeCitation.section ? ` · ${activeCitation.section}` : ""} · Verified{" "}
                    <span className="mono-num">{activeCitation.verified_date}</span>
                  </div>
                  {activeCitation.excerpt && (
                    <p className={styles.inspectorExcerpt}>{activeCitation.excerpt}</p>
                  )}
                  <a
                    href={activeCitation.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles.inspectorLink}
                  >
                    <span>Open official source</span>
                    <ExternalLink size={12} aria-hidden="true" />
                  </a>
                </div>
              )}

              <button
                type="button"
                className={styles.detailsToggle}
                aria-expanded={showFullDetails}
                onClick={() => setShowFullDetails((v) => !v)}
              >
                <span>Show full details</span>
                {showFullDetails ? (
                  <ChevronUp size={14} aria-hidden="true" />
                ) : (
                  <ChevronDown size={14} aria-hidden="true" />
                )}
              </button>

              {showFullDetails && (
                <div className={styles.detailsBox}>
                  <span>
                    Provider: <strong className="mono-num">{response.provider_used}</strong>
                  </span>
                  <span>
                    Verified Citations Only:{" "}
                    <strong>{response.verified_citations_only ? "Yes" : "No"}</strong>
                  </span>
                  <span>
                    Parcel BBL: <strong className="mono-num">{dossier.address.bbl}</strong>
                  </span>
                  <span>
                    Language: <strong className="mono-num">{response.language ?? language}</strong>
                  </span>
                </div>
              )}
            </section>
          )}
        </>
      )}
    </div>
  );
}
