# Phase 03 — Shared Navigation and Layout

Read Phase 00 and confirm Phase 02 acceptance.

## Objective
Build reusable navigation and footer across both routes.

## Implementation
- Add `src/components/layout/navbar.tsx`, `footer.tsx` and a separate `mobile-navigation.tsx` only if useful. Add `src/config/navigation.ts` for typed navigation definitions; optionally add `site.ts` for shared branding metadata if needed.
- Initial links: Home `/` and Live Tracker `/tracker`. No links to nonexistent routes. Use `next/link`; use exact root matching and appropriate active state (`aria-current="page"`).
- Brand: Voyager Tracker with a simple spacecraft/orbit mark and subtle After Hours Astrophysics attribution. Use a dark translucent navbar, restrained backdrop blur and sticky positioning if appropriate.
- Mobile menu must support keyboard operation, accessible name, expanded state, Escape dismissal and closing after navigation. Keep focus behavior appropriate for the chosen disclosure/menu pattern; do not trap focus unless implementing a modal.
- Keep root layout a Server Component; isolate route-aware and interactive behavior in focused Client Components. Include skip-to-content link and semantic header/nav/main/footer without nested main landmarks.
- Footer: project attribution, valid internal links, NASA/JPL data-source attribution and independent-project disclaimer. Do not link to the parent portal until operational; no NASA endorsement implied.
- Update global metadata for Voyager Tracker and remove default branding where appropriate. Do not change deployment settings.
- Add colocated navigation unit tests and focused Playwright navigation tests (e.g. `e2e/navigation.spec.ts`).

## Acceptance checklist
- [ ] Shared navbar/footer visible on both routes.
- [ ] Active links, mobile menu and keyboard navigation work.
- [ ] No dead links or overflow at representative widths.
- [ ] Tracker functionality unchanged; tests, lint, types and build pass.

## Stop and report
Summarize layout boundaries, accessibility and navigation configuration. No additional scientific routes.

Commit: `feat(frontend): implement shared navigation and layout`
