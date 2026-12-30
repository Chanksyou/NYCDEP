# Lane 5: `apps/web/`

**Scope:** Public-facing Next.js (TypeScript) + Tailwind + MapLibre GL civic UI for MyBlock DEP.
**Activate Skill:** `.agents/skills/civic-map-frontend/SKILL.md`
**Reference:** `packages/contracts/ts/schema.ts` & `fixtures/addresses/`.

## Hard Rules
- Import ALL API payload interfaces from `packages/contracts/ts/schema.ts` — never duplicate or hand-edit contract types.
- Follow WCAG 2.1 AA contrast, keyboard navigation, and mobile-first responsive layout.
- Never ship stubbed buttons or display-only fake controls; every visible control must work end-to-end and pass Playwright verification.
- Clearly distinguish Deterministic Rule Engine outputs from AI-synthesized answers, and link every citation badge to its official `nyc.gov/dep` source.
- Gate: `make check-web`.
