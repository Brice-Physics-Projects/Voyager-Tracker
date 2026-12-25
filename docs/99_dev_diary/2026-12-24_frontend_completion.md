# 2026-12-24 — Frontend Implementation and Structure Documentation

## Goal

Complete sections 1 through 11 of the frontend checklist, document the current
frontend project structure, and verify the implementation locally.

## Changes

- Scaffolded frontend tooling with npm scripts for development, linting,
  type checking, formatting, unit tests, browser tests, and production builds.
- Added a normalized backend API configuration and TypeScript contracts for
  spacecraft, image, timeline, combined-summary, and `detail` error responses.
- Implemented typed fetch functions for health, individual and combined
  spacecraft routes, NASA image search, and timeline filtering.
- Added loading, unavailable, upstream-error, timeout, stale-cache,
  partial-success, and retry states.
- Built separate Voyager 1 and Voyager 2 cards, combined and detailed views,
  and explicit units, UTC timestamps, provenance, and geometric signal-time
  explanations.
- Added the NASA image gallery with bounded pagination, separate spacecraft
  query state, asset-specific metadata, safe external links, and missing-data
  fallbacks.
- Added a chronological mission timeline with all, Voyager 1, and Voyager 2
  filters and clearly labeled historical event dates.
- Added responsive layout, semantic landmarks, skip navigation, visible focus
  indicators, external-link labeling, and reduced-animation behavior.
- Added Vitest unit and component tests plus a Playwright browser test.
- Updated the root and frontend README files and added
  `docs/01_architecture/01_frontend_structure.md`.

## Decisions

- The browser uses only normalized FastAPI routes and never calls JPL Horizons
  or NASA upstream services directly.
- Numeric response values remain numeric in API types and are formatted only
  when rendered.
- `NEXT_PUBLIC_API_URL` is the only frontend base-URL configuration; its value
  is browser-visible and must not contain credentials or secrets.
- Spacecraft route identifiers are restricted to `voyager-1` and `voyager-2`.
- Partial spacecraft results preserve successful entries and display unavailable
  entries separately.
- Stale cached responses are labeled as stale and cache expiration is rendered
  only as server metadata.
- Historical timeline dates remain separate from current position and telemetry
  information.

## Problems and Solutions

- The initial development shell used Node 18, while the Next.js and testing
  tooling required Node 20 or newer. Added a Node engine requirement and
  `.nvmrc`, then ran validation with Node 22.
- Vitest initially included the Playwright test directory and did not resolve
  the Next.js `@/` alias. Excluded `e2e/` from Vitest and configured the alias
  in `vitest.config.ts`.
- A gallery component test found both center and credit fallback text. Updated
  the assertion to verify both absent metadata values.
- Headless browser checks loaded successfully from `http://localhost:3000`,
  while `127.0.0.1:3000` is not an allowed CORS origin under the default backend
  configuration.
- Playwright initially found already-running local servers. Enabled
  `reuseExistingServer` in the browser-test configuration.

## Verification

- Formatting, TypeScript, ESLint, and production build checks pass.
- Vitest passes 27 tests across API, formatting, state, spacecraft, gallery,
  timeline, and accessible component behavior.
- Playwright passes the narrow-viewport key-route smoke test.
- Live FastAPI verification confirmed `/health`, CORS for
  `http://localhost:3000`, spacecraft responses, image results, and timeline
  responses.
- Narrow and wide browser screenshots confirmed that the responsive layout
  renders at 390 px and 1280 px widths.

## Lessons Learned

- A typed API boundary should preserve backend numeric values and validate
  route identifiers before constructing requests.
- Loading and failure states are scientific interpretation controls, not just
  UI decoration: stale, unavailable, and partial data must remain distinct.
- `NEXT_PUBLIC_*` variables are intentionally public and must never carry
  credentials.
- Component tests and browser tests cover different risks; both are useful for
  a frontend backed by live external services.
- Documentation should distinguish verified local behavior from hosting and
  deployed-route checks that require actual production URLs.

## Next Steps

- [ ] Select frontend and backend hosting after checking current pricing and
      runtime support.
- [ ] Configure exact production frontend origins and `NEXT_PUBLIC_API_URL`.
- [ ] Verify public browser CORS, `/health`, spacecraft, image, and timeline
      routes.
- [ ] Review hosting-specific build and server-runtime behavior.
