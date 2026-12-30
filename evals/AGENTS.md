# Lane 6: `evals/` & `governance/`

**Scope:** Independent Anti-MyCity adversarial test suite (>= 50 cases), citation-faithfulness scoring, EJNYC fairness checks, and OTI Local Law 35 / LL 188 disclosure generation.
**Activate Skill:** `.agents/skills/nyc-ai-governance-ll35/SKILL.md`

## Hard Rules
- **Independent Authorship:** Write black-box evaluation cases directly from verified NYC DEP rules (`corpus/manifest.yaml`) without copying implementation shortcuts from `services/`.
- Output compact pass/fail JSON summaries to `governance/eval_summary.json` (never dump verbose raw transcripts).
- Only a clean-context Evaluator may flip `verified: true` in `state/feature_list.json` after verifying live behavior.
- Gate: `make check-evals`.
