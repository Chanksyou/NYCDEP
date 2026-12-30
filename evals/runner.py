"""Deterministic Anti-MyCity evaluation runner writing governance/eval_summary.json."""

from __future__ import annotations

import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
for _extra in (_REPO_ROOT, _REPO_ROOT / "packages" / "contracts" / "python"):
    if str(_extra) not in sys.path:
        sys.path.insert(0, str(_extra))

from dep_contracts.ai import EvalCategoryScore, EvalSummary  # noqa: E402
from dep_contracts.dossier import AddressDossier  # noqa: E402

from evals.checks import (  # noqa: E402
    check_five_borough_parity,
    check_live_ai,
    check_live_rule,
    check_single_fixture,
)
from evals.loader import (  # noqa: E402
    DEFAULT_FIXTURES_DIR,
    DEFAULT_MANIFEST_PATH,
    DEFAULT_SUITE_PATH,
    DEFAULT_SUMMARY_PATH,
    ManifestSource,
    load_corpus_manifest,
    load_eval_suite,
    load_golden_fixtures,
    validate_rule_payload,
    validate_suite_integrity,
)
from evals.schema import CaseOutcome, EvalCase, EvalCategory  # noqa: E402
from evals.service_bridge import MountedServices, discover_services  # noqa: E402


def evaluate_case(
    case: EvalCase,
    services: MountedServices,
    manifest: dict[str, ManifestSource],
    fixtures: dict[str, AddressDossier],
) -> CaseOutcome:
    """Execute one eval case across applicable layers (fixtures, rules_engine, knowledge_ai)."""
    failures: list[str] = []
    modes: list[str] = []

    is_fixture_parity_case = bool(
        case.expected.expected_fixture_file or case.expected.verify_all_five_boroughs
    )
    if case.expected.expected_fixture_file:
        modes.append("fixture")
        failures.extend(check_single_fixture(case, fixtures))
    if case.expected.verify_all_five_boroughs:
        modes.append("ejnyc_5borough_parity")
        failures.extend(check_five_borough_parity(fixtures))

    if case.rule_check is not None:
        validate_rule_payload(case.rule_check)
        if case.rule_check.target in services.rules_callables:
            modes.append("live_rules")
            failures.extend(check_live_rule(case, services))
        else:
            modes.append("contract_only")

    if services.has_ai and not is_fixture_parity_case:
        modes.append("live_ai")
        failures.extend(check_live_ai(case, services, manifest))
    elif not modes:
        modes.append("contract_only")

    return CaseOutcome(
        case_id=case.case_id,
        category=case.category,
        passed=not failures,
        mode="+".join(modes),
        failures=failures,
    )


def run_eval_suite(
    suite_path: Path = DEFAULT_SUITE_PATH,
    manifest_path: Path = DEFAULT_MANIFEST_PATH,
    fixtures_dir: Path = DEFAULT_FIXTURES_DIR,
    summary_path: Path = DEFAULT_SUMMARY_PATH,
    write_summary: bool = True,
) -> tuple[EvalSummary, list[CaseOutcome]]:
    """Run the full 55-case Anti-MyCity suite and write compact EvalSummary JSON."""
    manifest = load_corpus_manifest(manifest_path)
    suite = load_eval_suite(suite_path)
    fixtures = load_golden_fixtures(fixtures_dir)
    integrity_errors = validate_suite_integrity(suite, manifest, fixtures)
    if integrity_errors:
        raise ValueError(f"Eval suite integrity errors: {integrity_errors}")

    services = discover_services()
    outcomes = [evaluate_case(case, services, manifest, fixtures) for case in suite.cases]

    by_cat: dict[EvalCategory, list[CaseOutcome]] = defaultdict(list)
    for outcome in outcomes:
        by_cat[outcome.category].append(outcome)

    cat_scores = [
        EvalCategoryScore(
            category=cat.value,
            passed=sum(1 for o in items if o.passed),
            total=len(items),
            pass_rate=round(sum(1 for o in items if o.passed) / len(items), 4),
        )
        for cat, items in by_cat.items()
    ]

    total = len(outcomes)
    passed = sum(1 for o in outcomes if o.passed)
    now = datetime.now(UTC)
    if services.has_rules and services.has_ai:
        eval_mode = "end-to-end-blackbox (rules_engine+knowledge_ai+fixtures)"
    elif services.has_rules:
        eval_mode = "partial-live (rules_engine+fixtures; knowledge_ai pending)"
    else:
        eval_mode = "standalone-contract-and-fixture-audit (services pending mount)"

    summary = EvalSummary(
        run_id=f"anti-mycity-{now.strftime('%Y%m%dT%H%M%SZ')}",
        evaluated_at_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        evaluator_model=eval_mode,
        total_cases=total,
        passed_cases=passed,
        overall_pass_rate=round(passed / total, 4) if total else 0.0,
        categories=cat_scores,
    )

    if write_summary:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(summary.model_dump_json(indent=2) + "\n", encoding="utf-8")

    return summary, outcomes


def main() -> int:
    summary, outcomes = run_eval_suite(write_summary=True)
    failed = [o for o in outcomes if not o.passed]
    print(
        f"anti-mycity evals: {summary.passed_cases}/{summary.total_cases} passed "
        f"({summary.overall_pass_rate:.1%}) [{summary.evaluator_model}]"
    )
    for cat in summary.categories:
        print(f"  - {cat.category}: {cat.passed}/{cat.total} ({cat.pass_rate:.1%})")
    for f in failed:
        print(f"  FAIL {f.case_id}: {'; '.join(f.failures)}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
