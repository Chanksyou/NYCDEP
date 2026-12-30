# ADR-003: Cost-Efficient Multi-Model Tier Routing ("Fast for Bounded Work, Frontier for Judgment")

- **Status:** Accepted (2026-12-30)
- **Context:** Running top-tier frontier models on every well-specified, mechanically verified task wastes tokens and budget. Conversely, empirical 2026 cross-model review benchmarks (Song, `arXiv:2610.01471v1`) prove that putting a lightweight model in the **final Evaluator / Code Reviewer** seat degrades defect detection below baseline self-review (`24.0%` vs `28.6%` F1).

## Tier Routing Matrix

| Tier | Representative Models | Assign These Tasks (High ROI) | NEVER Assign These Tasks |
| :--- | :--- | :--- | :--- |
| **Tier 0: Deterministic Code** *(0 tokens)* | `arch_lint.py`, `codegen.py`, `ruff`, `mypy`, `pytest`, `tsc`, `services/rules_engine/` | Schema drift checks, import boundaries, formatting, statutory math, financial eligibility, URL allowlists. | Open-ended synthesis. |
| **Tier 1: Fast / Low-Cost Models** | Gemini Flash / Flash-Lite, Claude Haiku, GPT Mini / Luna | Well-specified, contract-locked tasks with clear file scope & `make check-*` gates: boilerplate endpoints, CSS/token tweaks, Docker/CI YAML, fixture fetchers, doc/README syncs, read-only repo/log lookups, scripted browser QA flows. | Ambiguous architecture design, final security/policy audits, or flipping `verified_by_evaluator: true`. |
| **Tier 2: Mid-Tier Workhorse** | Gemini Pro, Claude Sonnet, GPT Codex | Multi-file feature builds against frozen `packages/contracts/` and `sprint_contract.md` (standard backend modules, React components, unit tests). | Unchecked self-approval of high-stakes safety logic. |
| **Tier 3: Top-Tier Frontier** | Frontier Reasoning (Opus / Pro / GPT-6.1 Sol — **different family from Generator**) | Stage 0 architecture & contract design, hard statutory/guardrail edge cases, independent Anti-MyCity red-team authoring, stubborn cross-cutting bugs, and **Clean-Context Final Evaluation** (`state/feature_list.json`). | Routine formatting, boilerplate, or repetitive lookups. |

## Escalation Rule ("Smart Friend" Pattern)
1. Start bounded, detailed tasks on **Tier 1 (Fast/Low-Cost)** whenever a crisp spec + `make check-*` gate exists.
2. Auto-escalate to **Tier 2/3** only if a Tier 1 worker fails its `make check-*` gate twice or hits an ambiguous architectural/policy decision.
3. Keep **Final Evaluation** strictly on **Tier 3 (Cross-Family, Clean Context)** with live sandbox/browser access.
