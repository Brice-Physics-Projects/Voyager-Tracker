# Voyager Tracker — Frontend Release Checklist

**IDE:** WebStorm | **Stack:** Next.js, React, TypeScript, Tailwind, Vitest, Playwright

Follow the [master roadmap](00_master_launch_checklist.md). The redesign is complete; focus on release preparation, not new features.

## C01 — Baseline and dependencies
- [ ] Commit and push Phase 06 changes (master A01).
- [ ] Verify Node 22.22.2 and npm 10.9.7 baseline.
- [ ] Investigate extraneous @emnapi/runtime, @img/sharp-wasm32 and tslib using npm explain.
- [ ] Verify clean npm ci installation and lockfile reproducibility.
- [ ] Document ESLint 9 compatibility debt; avoid unnecessary upgrades.

## C02 — Backend integration (after B08)
- [ ] Review backend audit changes and TypeScript interfaces.
- [ ] Evaluate runtime response validation and handle malformed/missing data.
- [ ] Verify stale-data indicators, epoch and retrieval timestamps.
- [ ] Verify scientific units, formatting and safe public error messages.
- [ ] Execute local full-stack regression tests.

## C03 — Accessibility and visual acceptance
- [ ] Inspect both routes at mobile, tablet and desktop widths.
- [ ] Verify keyboard navigation, focus rings and skip link.
- [ ] Perform manual screen-reader checks.
- [ ] Measure text and interactive-element contrast.
- [ ] Verify reduced motion and JavaScript-free landing content.
- [ ] Verify loading, empty and error states and horizontal overflow.
- [ ] Resolve significant accessibility defects; document review limitations.

## C04 — Scientific content and imagery
- [ ] Review historical facts and scientific terminology.
- [ ] Verify image credits, source links and asset-specific usage terms.
- [ ] Resolve outstanding JPL HTTP 403 verification limitation through authoritative sources.
- [ ] Distinguish illustrations from photographs.
- [ ] Verify independent-project disclaimer and NASA/JPL attribution.
- [ ] Distinguish calculated ephemerides from received telemetry.

## C05 — Metadata and discoverability
- [ ] Confirm canonical production hostname.
- [ ] Configure metadataBase and canonical page URLs.
- [ ] Finalize titles, descriptions, Open Graph and social card imagery.
- [ ] Verify favicon and browser identity.
- [ ] Configure sitemap and robots policy.
- [ ] Prevent unintended staging indexing (access controls where needed).
- [ ] Evaluate structured data if appropriate.

## C06 — Production configuration (after B10)
- [ ] Confirm hosting provider and monorepo frontend root.
- [ ] Verify production Node runtime.
- [ ] Configure NEXT_PUBLIC_API_URL with verified HTTPS backend address; confirm exact variable name in source.
- [ ] Verify build-time environment configuration and no localhost fallback in production.
- [ ] Verify no client-side secrets.
- [ ] Review external image host allowlist and security headers.
- [ ] Document deployment and rollback procedures.

## C07 — Final local verification
- [ ] Run clean dependency installation and complete verification suite.
- [ ] Verify landing remains backend-independent.
- [ ] Repeat production-build performance and CLS checks; distinguish rendering from data retrieval.
- [ ] Update release documentation and commit approved changes.

```bash
nvm use
node -v
npm -v
npm ci
npm ls --depth=0
npm run format:check
npm run lint
npm run typecheck
npm run test
npm run build
npm run test:e2e
npm audit
npm audit --omit=dev
git diff --check
```

Baseline: 29 unit tests, 10 Playwright tests, zero reported npm vulnerabilities. Start the backend as required by integration tests.

Suggested commit: `chore(frontend): prepare Voyager Tracker for production deployment`

## C08 — Production deployment
- [ ] Deploy approved revision to preview/staging or restricted production where supported.
- [ ] Configure frontend subdomain, DNS and HTTPS.
- [ ] Verify landing and tracker routes.
- [ ] Verify browser-to-backend requests and production CORS.
- [ ] Verify NASA imagery, navigation and footer links.
- [ ] Verify browser console and hydration behavior.
- [ ] Verify social metadata, sitemap and robots responses.

## C09 — Final public acceptance
- [ ] Test desktop, physical mobile device and multiple browsers.
- [ ] Verify tracker calls to action, distances, signal travel times, timeline and gallery.
- [ ] Verify backend failure and stale-data presentation using safe controlled tests.
- [ ] Verify production accessibility basics and responsive behavior.
- [ ] Verify monitoring, hosting alerts and rollback readiness.
- [ ] Capture production screenshots and record deployed revision.
- [ ] Approve frontend for public release and return to master A09.

## Acceptance gate
- [ ] All automated checks and production build pass.
- [ ] Production API connectivity and HTTPS verified.
- [ ] No unresolved critical/high release blockers.
- [ ] Significant accessibility defects resolved and imagery usage verified.
- [ ] Canonical/social metadata and indexing policy established.
- [ ] Safe failure handling and rollback documented.

## Limitations
Based on Phase 06 reports rather than independent code inspection. Hosting and production URLs remain proposed. Local lab performance is not production field performance; automated accessibility checks do not establish formal WCAG compliance.
