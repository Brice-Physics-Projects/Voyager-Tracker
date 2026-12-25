# Frontend Architecture and Release Verification

The Next.js, React, and TypeScript application lives in `frontend/`. It is an
independent After Hours Astrophysics project with two App Router routes:

| Route      | Responsibility                                                             | Rendering                              |
| ---------- | -------------------------------------------------------------------------- | -------------------------------------- |
| `/`        | Mission introduction, sourced static facts, landing imagery, tracker links | Server-rendered                        |
| `/tracker` | Calculated positions, NASA image gallery, historical timeline              | Client state for requests and controls |

The shared root layout provides metadata defaults, font loading, global CSS,
skip navigation, navbar, and footer. The landing route does not fetch backend
data and remains available if FastAPI or JavaScript is unavailable. The
dashboard keeps asynchronous request state in its focused client components;
it does not move the whole application layout to the client.

## Source responsibilities

```text
frontend/
├── .env.example
├── .nvmrc
├── README.md
├── e2e/
│   ├── app.spec.ts
│   └── navigation.spec.ts
├── public/images/
│   ├── backgrounds/voyager-deep-space-artist-concept.jpg
│   └── spacecraft/{voyager-1-launch,voyager-2-launch}.jpg
└── src/
    ├── app/
    │   ├── globals.css
    │   ├── layout.tsx
    │   ├── page.tsx
    │   └── tracker/page.tsx
    ├── components/
    │   ├── landing/                 # Server-rendered mission sections
    │   ├── layout/                  # Responsive navbar, footer
    │   ├── image-gallery.tsx        # Client gallery and pagination
    │   ├── request-state.tsx         # Loading and failure feedback
    │   ├── spacecraft-card.tsx       # Scientific labels, units, provenance
    │   └── timeline.tsx              # Client historical timeline/filter
    ├── config/navigation.ts          # Internal route links and active matching
    ├── lib/                          # Backend config, API, formatting, errors
    └── types/api.ts                  # Normalized response expectations
```

Unit/component tests are colocated with `src` modules. `e2e/` contains
Playwright regression coverage; configuration is in `vitest.config.mts` and
`playwright.config.ts`. ESLint, Prettier, TypeScript, and package scripts are
defined under `frontend/`. Generated files (`node_modules`, `.next`, test
results, and TypeScript build metadata) are not source architecture.

## Data and failure flow

`NEXT_PUBLIC_API_URL` is normalized by `src/lib/backend-config.ts`, then
`src/lib/api.ts` constructs same-origin or configured GET requests with an
AbortController timeout. Helpers return typed responses for spacecraft,
gallery, timeline, and health requests. `src/lib/request-state.ts` classifies
timeouts, unavailable backend, upstream errors, and generic errors. UI
components render pending, partial, failure, retry, empty, and stale-cache
states.

TypeScript response interfaces are not runtime validators. Only the backend
normalizes NASA/JPL upstream data. Do not add direct upstream API calls to
browser code, change contracts, or infer scientific correctness from a
successful HTTP response. Backend review should confirm response validation,
ephemeris epoch/frame/origin/correction, units, geometric light-time
approximation, stale-cache policy, NASA source attribution, and that returned
error details are safe for public display. The frontend labels positions as
calculated ephemerides rather than received telemetry and separates position
epoch from retrieval time.

## Navigation, visual system, and assets

`src/config/navigation.ts` is the single list of implemented internal routes.
The responsive navbar marks active links, provides a disclosure state for
mobile, and supports Escape with focus restored to its button. A skip link
targets each route's main content. The footer links only implemented pages
and keeps After Hours Astrophysics attribution and the independent-project
disclaimer independent of the parent site's availability.

`src/app/globals.css` owns CSS custom properties for deep-space surfaces,
signal blue, golden-record accents, typography, spacing, borders, and focus.
It also contains responsive layouts and the `prefers-reduced-motion` rule.
Atmospheric starfield and hover effects are CSS-only; reduced motion disables
animation and transition. Prefer server-rendered markup and CSS/native
interactions over additional client effects or animation libraries.

The landing hero is an artist's concept and is identified as such. Launch
photographs have nearby NASA/KSC or NASA/JPL-Caltech credits. Exact NASA/JPL
asset references, source links, and usage caveats are maintained in
[`frontend/README.md`](../../frontend/README.md). Next Image optimizes local
landing files; tracker gallery thumbnails remain external backend-returned
NASA URLs with missing-data fallbacks. The listed JPL image pages returned
HTTP 403 during this audit, so asset credit labels were checked against the
existing project records but current page-specific usage terms could not be
independently revalidated.

## Configuration and operations

Runtime: Node.js `22.22.2` from `.nvmrc` and npm `10.x` as required in
`package.json`. Copy `.env.example` to `.env.local`; the sole frontend
configuration is the public `NEXT_PUBLIC_API_URL`, defaulting to
`http://localhost:8000`. Never place secrets in browser-exposed variables.
Production requires a concrete frontend URL and exact backend CORS origin; no
domain, hosting provider, canonical URL, or deployed backend is configured by
this repository.

There is no app-specific `loading.tsx` or `error.tsx`: data views own their
request states, and the landing route is static. The API client uses a
10-second timeout and bounds image pagination. Runtime JSON schema validation,
telemetry, global caching, offline dashboard support, and server-side
rendered/live data are not implemented.

## Phase 06 verification record

Verified from `frontend/` on 2026-12-25 with Node.js 22.22.2, npm 10.9.7,
Google Chrome 159, the production Next.js build, and a locally reachable
FastAPI service. Results:

- `npm ls --depth=0`: dependencies present; three extraneous installed
  packages were reported (`@emnapi/runtime`, `@img/sharp-wasm32`, `tslib`).
  They are not direct manifest dependencies and were not pruned.
- `npm run format:check`, `npm run lint`, `npm run typecheck`, and
  `npm run test`: pass; 29 unit tests across 10 files.
- `npm run build`: passes; `/` and `/tracker` statically prerender.
- `npm run test:e2e`: pass; 10 Playwright tests against production output,
  including direct route responses, live local backend data, landing with
  backend blocked, JavaScript disabled, reduced motion, keyboard navigation,
  loaded local images, and viewport coverage.
- `npm audit` and `npm audit --omit=dev`: zero reported vulnerabilities.
- `git diff --check`: pass. `git ls-files -ci --exclude-standard` reported no
  tracked ignored files. No backend, lockfile, API contract, or environment
  template was changed.
- Live FastAPI `/health`, `/api/spacecraft`, `/api/images`, and `/api/timeline`
  each returned HTTP 200. A server was already listening on port 8000; no
  project-owned backend process was started.
- Representative screenshots are under `frontend/test-results/phase-06/`:
  landing and tracker at 375×812, 768×1024, and 1440×900. No horizontal
  overflow was observed; CLS remained below 0.1 at all three widths.

### Performance lab sample

Production `next start`, Google Chrome 159 on Linux, 1440×900 viewport, three
fresh contexts per route; local warm server/cache; FCP, LCP, CLS and TBT
collected through browser Performance APIs. Medians:

| Route      |    FCP |    LCP |    CLS |   TBT |
| ---------- | -----: | -----: | -----: | ----: |
| `/`        | 664 ms | 664 ms | 0.0000 | 56 ms |
| `/tracker` | 156 ms | 156 ms | 0.0000 | 29 ms |

The tested pages loaded locally optimized landing imagery. Tracker thumbnails
were served from NASA's external image host during this run. Eight
same-origin JavaScript resources transferred about 153 KB total (498 KB
decoded) on either route. No Lighthouse score was collected; these local
measurements are not a proxy for production field performance, cold-cache
experience, mobile CPU, or variable network conditions.

The initial production measurement found tracker CLS around 0.26 from the
asynchronous dashboard sections replacing small loading content. The tracker
now reserves minimum loading space for the data panel, and E2E tests assert
layout shift below 0.1 on mobile, tablet, and desktop. This is a pragmatic
minimum reservation; error and partial responses may have different final
height.

Accessibility verification was limited to source review and existing browser
automation for semantic landmarks/headings, skip link, visible focus,
navigation state and keyboard use, image alternatives, reduced motion,
JavaScript-free landing content, and request/error status semantics. Contrast
was not measured with a dedicated tool; assistive-technology testing and
formal WCAG conformance review remain outstanding. Do not claim compliance
from these automated checks.

## Release prerequisites and remaining limitations

No critical or high frontend release-blocking defect remains in the verified
local environment. Before public deployment, resolve these prerequisites:

- **High — deployment connectivity:** choose hosting and production domains,
  set `NEXT_PUBLIC_API_URL` and exact FastAPI CORS origin, then verify all API
  routes from the deployed browser. No production URL is assumed or configured.
- **Medium — social discovery:** decide canonical URL, route-aware Open Graph
  URL, share-card image, sitemap, and robots policy; current metadata has no
  invented production domain or dedicated social image.
- **Medium — scientific/backend assurance:** separately review backend
  calculation, source data, schema validation, stale-data policy, and
  sanitization of public error details. Frontend review did not alter or
  certify those contracts.
- **Low — dependency tree hygiene:** reconcile the three locally extraneous
  installed modules with a clean `npm ci` environment; no manifest/lockfile
  change or pruning was warranted.
- **Low — assurance depth:** perform a manual screen-reader/keyboard and
  contrast review and run Lighthouse or equivalent on agreed deployment
  infrastructure if release policy requires those records.
- **Low — external asset availability:** tracker gallery rendering and remote
  image availability depend on NASA endpoints and user network; the static
  landing assets remain local.

Keep root and frontend README setup instructions, source credits, route
responsibilities, and test scripts aligned with the implementation when
maintaining the app. Deployment, hosting selection, domain decisions, and
production API verification are intentionally out of scope here.
