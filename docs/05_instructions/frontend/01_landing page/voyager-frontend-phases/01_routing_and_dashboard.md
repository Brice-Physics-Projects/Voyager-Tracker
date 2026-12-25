# Phase 01 — Routing and Dashboard Separation

Read Phase 00 first.

## Objective
Move the working scientific dashboard to `/tracker` while establishing `/` as the future landing page.

## Implementation
- Inspect `src/app/page.tsx` and its imports. Move the dashboard composition to `src/app/tracker/page.tsx` or extract a focused component if necessary to preserve existing server/client boundaries.
- Preserve spacecraft cards, timeline, gallery, request states, refresh behavior and API configuration. Do not relocate existing scientific components unnecessarily.
- Replace `/` with a minimal accessible temporary introduction and `next/link` to `/tracker`. This temporary content will be replaced in phase 04.
- Preserve root layout and styling for now. Add route-level loading/error boundaries only where justified; do not replace existing per-request error handling.
- Update `e2e/app.spec.ts` to target `/tracker` for existing dashboard assertions; add a basic root-to-tracker navigation check. Preserve coverage rather than deleting assertions.
- Ensure relative imports still resolve and no duplicated dashboard fetches are introduced at `/`.

## Acceptance checklist
- [ ] `/` and `/tracker` render and navigation works.
- [ ] Existing spacecraft data, gallery and timeline behavior unchanged.
- [ ] Loading, failure and refresh behavior preserved.
- [ ] Existing unit tests and updated browser tests pass.
- [ ] Lint, types and production build pass.

## Stop and report
List changed files, route behavior and regression results. Do not implement the final visual design yet.

Commit: `refactor(frontend): separate tracker route from landing page`
