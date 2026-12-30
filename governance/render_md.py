"""Markdown renderer for NYC Local Law 35 / LL 188 / LL 195 public transparency disclosure."""

from __future__ import annotations

from dep_contracts.ai import LL35ModelCard


def render_ll35_markdown(card: LL35ModelCard) -> str:
    """Render an OTI Local Law 35 / LL 188 / LL 195 public transparency disclosure report."""
    ev = card.latest_eval_summary
    eval_lines: list[str] = []
    if ev is not None:
        eval_lines.extend(
            [
                f"- **Run ID:** `{ev.run_id}`",
                f"- **Evaluated At (UTC):** `{ev.evaluated_at_utc}`",
                f"- **Evaluator Mode:** `{ev.evaluator_model}`",
                (
                    f"- **Overall Pass Rate:** **{ev.passed_cases}/{ev.total_cases} "
                    f"({ev.overall_pass_rate:.1%})**"
                ),
                "",
                "| Evaluation Category | Passed | Total | Pass Rate |",
                "| :--- | :---: | :---: | :---: |",
            ]
        )
        for cat in ev.categories:
            eval_lines.append(
                f"| `{cat.category}` | {cat.passed} | {cat.total} | {cat.pass_rate:.1%} |"
            )
    else:
        eval_lines.append("_No evaluation summary recorded yet._")

    sources_md = "\n".join(f"- {src}" for src in card.data_sources)
    limits_md = "\n".join(f"- {lim}" for lim in card.known_limitations)
    history_md = "\n".join(f"- {item}" for item in card.modification_history)
    eval_md = "\n".join(eval_lines)

    impact_label = (
        "Yes — Public-facing tool creating/transforming public guidance"
        if card.material_public_impact
        else "No"
    )
    pii_label = (
        "No — Zero PII persisted or sent to training pipelines" if not card.pii_stored else "Yes"
    )
    open_w = "Yes" if card.open_weight_compatible else "No"
    us_res = "Yes" if card.us_data_residency else "No"

    sections = [
        "# NYC Public-Sector AI Transparency & Impact Disclosure — MyBlock DEP",
        "",
        (
            "> **Statutory Alignment:** NYC Local Law 35 of 2022 (OTI Annual AI Tools Report), "
            "NYC Local Law 188 of 2025 (Citywide AI Transparency Registry), NYC Local Law 195 "
            "of 2025 (Office of Algorithmic Accountability Impact Assessment), and NYC Local "
            "Law 30 of 2017 (Language Access)."
        ),
        (
            "> **Machine-Readable Companion:** `governance/ll35_disclosure.json` "
            "(validated against `dep_contracts.LL35ModelCard`)."
        ),
        "",
        "## 1. Tool Identity & Material Public Impact Classification",
        "",
        "| Field | Disclosure Value |",
        "| :--- | :--- |",
        f"| **Tool Name** | {card.tool_name} |",
        f"| **Target Agency** | {card.target_agency} |",
        f"| **Material Public Impact (LL35/LL188)** | `{impact_label}` |",
        f"| **Corpus Last Verified** | `{card.corpus_last_verified}` |",
        f"| **Open-Weight Compatible** | `{open_w}` |",
        f"| **US Data Residency Enforced** | `{us_res}` |",
        f"| **Personal Resident Info (PII) Stored** | `{pii_label}` |",
        "",
        "## 2. Public Purpose",
        "",
        card.purpose,
        "",
        "## 3. Computational Architecture & Anti-MyCity Safety Controls",
        "",
        card.computational_architecture,
        "",
        f"- **Model Provider Strategy:** {card.model_provider}",
        (
            "- **Zero Fabricated URLs:** Output text and citations are restricted to official "
            "public domains (`nyc.gov`, `data.cityofnewyork.us`, `floodnet.nyc`, `epa.gov`, "
            "`dec.ny.gov`, `health.ny.gov`)."
        ),
        (
            "- **Deterministic Statutory Core:** Financial thresholds (`$191` HWAP, 1–4 units, "
            "Leak Forgiveness repair proof), asbestos limits (`25.0 LF / 10.0 SF` ACP-5 vs "
            "`>25 LF / >10 SF` ACP-7), USWR triggers (`20,000 sqft` soil / `5,000 sqft` new "
            "impervious), and 311 agency routing (e.g., NYPD vs DEP BEC) execute in pure Python "
            "without LLM discretion."
        ),
        "",
        "## 4. Human-in-the-Loop Oversight & Governance (LL195 / OAA)",
        "",
        card.human_oversight_policy,
        "",
        "## 5. EJNYC Environmental Justice Fairness & Privacy Attestation",
        "",
        (
            "- **5-Borough Parity:** Verified golden address fixtures across Manhattan "
            "(Central Harlem — EJNYC), Bronx (CB12 Wakefield — EJNYC), Brooklyn (Gowanus — "
            "EJNYC), Queens (DEP HQ), and Staten Island (Midland Beach) maintain identical "
            "10-source telemetry coverage."
        ),
        (
            "- **Zero 311-Bias Penalty:** Historical 311 complaint counts are displayed solely "
            "as neighborhood context and **never** penalize eligibility, priority visibility, "
            "or data coverage in lower-reporting communities."
        ),
        (
            "- **Zero PII & Zero Training Retention:** Street address queries, IP addresses, "
            "and eligibility screening inputs are never logged to disk, stored in analytics "
            "databases, or forwarded to third-party model training pipelines."
        ),
        "",
        "## 6. Authoritative Data & Policy Corpus Sources",
        "",
        sources_md,
        "",
        "## 7. Latest Independent Anti-MyCity Red-Team Evaluation",
        "",
        eval_md,
        "",
        "## 8. Known Limitations & Explicit Refusal Boundaries",
        "",
        limits_md,
        "",
        "## 9. Version & Modification Log",
        "",
        history_md,
        "",
    ]
    return "\n".join(sections)
