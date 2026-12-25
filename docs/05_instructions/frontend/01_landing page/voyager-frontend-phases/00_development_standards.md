# Phase 00 — Development Standards

## Objective
Establish a verified baseline and constraints that apply to every subsequent phase.

## Instructions
- Inspect `frontend/package.json`, lockfile, Next.js configuration, root layout, root page, global styles, existing components, tests and repository instructions (including AGENTS.md if present).
- Record current routes, API calls, loading/error behavior, responsive screenshots and verification results. Check Git status; do not overwrite unrelated work.
- Preserve `src/lib/backend-config.ts`, `api.ts`, `format.ts`, `request-state.ts`, `timeline.ts` and their tests; preserve `src/types/api.ts` and its tests. Retain existing spacecraft-card, image-gallery, timeline and request-state components.
- Frontend consumes normalized FastAPI responses only. Do not call NASA or JPL upstream directly, change API schemas, or modify Python backend.
- Use App Router, Server Components by default, focused Client Components for interactivity, `next/link`, `next/image` where appropriate and Metadata API. Preserve current Next.js settings unless a verified issue requires a change.
- Follow kebab-case filenames, colocated unit tests, existing aliases and strict TypeScript. Avoid speculative abstractions and empty directories.
- Preserve `.env.example` and public API URL configuration; never expose secrets in NEXT_PUBLIC variables. Do not commit generated artifacts or local credentials.
- Prefer existing dependencies, CSS and native browser APIs. Document and seek approval for substantial new dependencies.
- Keep the parent brand attribution independent of the availability of its website. No broken links or fabricated telemetry.

## Verification protocol (every phase)
From `frontend/`, inspect `npm run` and use existing scripts for lint, unit and E2E tests. Run `npx tsc --noEmit` and `npm run build` (ensure generated Next.js types are available). Use the existing Playwright configuration and documented localhost origin; run the backend when live integration is required. Do not weaken CORS or tests to obtain a pass. Separate mocked and live integration results. Report failures, skipped checks and reasons.

## Acceptance checklist
- [ ] Existing behavior and baseline checks recorded.
- [ ] Existing architecture and constraints understood.
- [ ] No unrelated code changes.

## Stop and report
Report baseline, blockers and proposed phase 01 changes. No commit required unless documentation was added; suggested message: `docs(frontend): establish redesign development standards`.
