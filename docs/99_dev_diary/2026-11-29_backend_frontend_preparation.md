# 2026-11-29 - Backend Features and Frontend Preparation

## Goal

Record recent backend and documentation work before beginning the frontend.

## Changes

- Added individual and combined spacecraft routes for both Voyagers, with
  separate Earth-centered distance and geometric signal-delay estimates.
- Added process-local spacecraft caching, stale-response metadata, environment
  configuration, and CORS.
- Added NASA image search and a locally curated mission timeline with source
  links, along with service and route tests.
- Created a frontend checklist; no frontend application has been scaffolded.
- Updated the architecture, data-source notes, README, and backend checklist
  to distinguish implemented functionality from remaining work.

## Decisions and Limitations

- Positions are calculated geometric ephemerides, not live telemetry. The
  position epoch and upstream retrieval time are distinct.
- Position cache fallback uses the current spacecraft/epoch key; broad exception
  handling remains open as BE-AUD-009.
- The Voyager 2 fixture's claimed independent verification and retrieval time
  are not established by its test. A documented official comparison remains
  open as BE-AUD-007.
- Timeline data is package-local, but inclusion in a built and installed wheel
  remains to be verified. A recorded review of each timeline entry against its
  source is still needed. Image rights and credits must be checked per asset.
- Ongoing documentation checklist items remain unchecked because they recur.

## Verification

- Earlier phase reports recorded 91 passing tests after the image service and
  98 after the timeline, with Ruff and Pyright passing at those points.
- This documentation update did not repeat those checks or verify a live
  frontend-to-backend request.

## Next Steps

- [ ] Independently verify the Voyager 2 fixture against official Horizons output.
- [ ] Narrow the stale-cache exception handling, review timeline sources, and
      verify package contents.
- [ ] Scaffold the frontend and verify a browser request to the backend.
