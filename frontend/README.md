# Voyager Tracker Frontend

Independent, server-rendered mission introduction and scientific dashboard for
the Voyager Tracker FastAPI application. The browser consumes normalized
backend responses; it does not call NASA or JPL data services directly.
Voyager Tracker is an independent After Hours Astrophysics project, not an
official NASA site.

## Routes and structure

| Route      | Responsibility                                                        |
| ---------- | --------------------------------------------------------------------- |
| `/`        | Static, backend-independent Voyager mission introduction              |
| `/tracker` | Interactive spacecraft, image-gallery, and mission-timeline dashboard |

```text
src/
├── app/                 # App Router pages, shared layout, global CSS
├── components/
│   ├── landing/         # Server-rendered landing-page sections
│   ├── layout/          # Responsive navbar and shared footer
│   ├── image-gallery.tsx
│   ├── request-state.tsx
│   ├── spacecraft-card.tsx
│   └── timeline.tsx
├── config/navigation.ts # Implemented internal route links
├── lib/                 # Backend URL, API client, formatting, request state
└── types/api.ts         # Frontend contracts for normalized API responses
e2e/                     # Playwright browser and responsive regression checks
public/images/           # Locally served, credited NASA/JPL landing imagery
```

The root layout owns global CSS, metadata, skip navigation, shared navigation,
and footer. The landing route and its content are Server Components. The
tracker, mobile navigation, gallery, and timeline use focused Client
Components for state, browser navigation, and requests. CSS custom properties
in `src/app/globals.css` hold the space palette, layout tokens, surfaces, and
focus color; the same file contains the Tailwind 4 theme bridge and responsive
styles.

### Backend integration and interpretation

`NEXT_PUBLIC_API_URL` configures the browser API base URL. Its value is public;
never put credentials or other secrets in a `NEXT_PUBLIC_*` variable. The
default is `http://localhost:8000`. The client makes GET requests to:

| Endpoint                          | Use                                          |
| --------------------------------- | -------------------------------------------- |
| `/health`                         | General backend availability                 |
| `/api/spacecraft`                 | Combined calculated spacecraft summary       |
| `/api/spacecraft/{spacecraft_id}` | Individual spacecraft response               |
| `/api/images`                     | Backend-normalized NASA image search results |
| `/api/timeline`                   | Historical mission events                    |

The client applies a 10-second request timeout, validates image and timeline
external links before rendering, bounds image pagination, and maps failures to
loading, unavailable, upstream-error, timeout, partial, and retry states.
Response types in `src/types/api.ts` describe the frontend's expected normalized
contract; they do not validate arbitrary JSON at runtime. Backend schema,
ephemeris calculations, source-data correctness, and freshness policy require
separate backend/scientific review.

Spacecraft positions and speeds are calculated NASA/JPL Horizons ephemerides,
not received engineering telemetry or a live communications feed. Position
epoch and retrieval time are distinct. Cards label the reference origin/frame,
UTC time scale, units, correction, cache status, Earth-distance origin, and
geometric light-time approximation. Stale cache values are explicitly labeled;
missing optional image metadata has a visible fallback.

## Requirements and local development

Use Node.js `22.22.2` (pinned in `.nvmrc`) and npm `10.x` as declared by
`package.json`.

```bash
npm ci
cp .env.example .env.local
npm run dev
```

Run FastAPI on `http://localhost:8000` for live tracker data; open
`http://localhost:3000`. The landing page does not require the backend. For
another HTTP(S) backend origin, set `NEXT_PUBLIC_API_URL` in `.env.local` and
configure that backend's CORS allowlist for the exact frontend origin. Do not
broaden CORS as a workaround.

## Design, motion, and accessibility

The dark space palette, signal blue, gold, typography, spacing, surface, and
focus tokens are centralized in `src/app/globals.css`. Use semantic HTML,
preserve heading and landmark hierarchy, keep keyboard focus visible, label
interactive navigation and controls, and provide meaningful image alt text.
Atmospheric effects use CSS only and are disabled by the global
`prefers-reduced-motion: reduce` rule. Avoid adding animation dependencies or
making scientific data conditional on JavaScript.

Automated verification covers navigation, skip-link focus, mobile menu
keyboard behavior, reduced motion, server-rendered landing content with
JavaScript disabled, image loading, browser errors, overflow, and sampled
layout shift. This is not a full screen-reader, manual keyboard, color-contrast,
or formal WCAG audit; no conformance claim is made.

## Images and scientific sources

Landing images are local optimized JPEGs served using `next/image`; credits
appear next to the images and in the shared attribution. Source and asset notes:

| File                                                              | Source / credit                                                                                               | Depiction                          |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| `public/images/backgrounds/voyager-deep-space-artist-concept.jpg` | [PIA21839](https://www.jpl.nasa.gov/images/pia21839-voyager-in-deep-space-artist-concept/) — NASA/JPL-Caltech | Artist's concept, not a photograph |
| `public/images/spacecraft/voyager-1-launch.jpg`                   | [PIA17464](https://www.jpl.nasa.gov/images/pia17464-voyager-1-launch-1977/) — NASA/KSC                        | Voyager 1 launch                   |
| `public/images/spacecraft/voyager-2-launch.jpg`                   | [PIA21744](https://www.jpl.nasa.gov/images/pia21744-voyager-2-launch/) — NASA/JPL-Caltech                     | Voyager 2 launch                   |

The tracker gallery displays backend-returned NASA Image and Video Library
URLs, credits, NASA IDs, and source links; those remote images depend on the
upstream host and network. Landing mission facts and crossing dates are
referenced to the [NASA mission overview](https://science.nasa.gov/mission/voyager/mission-overview/),
[interstellar mission](https://science.nasa.gov/mission/voyager/interstellar-mission/),
and [fast facts](https://science.nasa.gov/mission/voyager/fast-facts/). NASA
content reuse is subject to NASA media guidelines and asset-specific
restrictions. No NASA insignia is used or endorsement implied. The parent
brand link is text attribution; the parent website's availability is not
required by the app.

## Testing and production

```bash
npm run format:check
npm run lint
npm run typecheck
npm run test
npm run build
npm run start
npm run test:e2e
npm audit
npm audit --omit=dev
```

Playwright starts/reuses FastAPI and Next.js on localhost and uses
`/usr/bin/google-chrome`; its browser must be installed at that path or the
configuration updated deliberately. E2E tests include live local backend
requests as well as an explicitly backend-independent landing-page check.
Production build and start must be exercised separately from dev-server tests.

Final local release-check screenshots are captured under
`test-results/phase-06/` at 375×812, 768×1024, and 1440×900 for both routes.
The production lab run used Google Chrome 159 on this Linux workstation, a
1440×900 viewport, the local optimized Next.js build, warm local server/cache,
and three fresh browser contexts per route. Medians were:

| Route      |    FCP |    LCP |    CLS |   TBT |
| ---------- | -----: | -----: | -----: | ----: |
| `/`        | 664 ms | 664 ms | 0.0000 | 56 ms |
| `/tracker` | 156 ms | 156 ms | 0.0000 | 29 ms |

These are local lab samples, not Lighthouse scores or production field
performance; backend/network conditions and cold-cache runs were not
characterized. The client transferred about 153 KB of same-origin JavaScript
(498 KB decoded across 8 script resources) on each route. `next/image` served
the three local landing assets as optimized WebP resources; the tracker gallery
intentionally relies on backend-provided remote NASA thumbnails. Lighthouse
and accessibility-tree audits were not available in this verification run.

## Limitations and deployment prerequisites

- No production frontend domain/canonical URL or parent-site URL is confirmed.
  Decide hosting, public origins, DNS/TLS, canonical URL, Open Graph URL, and
  social-sharing image before deployment. Metadata currently avoids invented
  production URLs; no `robots.txt` or sitemap is defined.
- Set the production `NEXT_PUBLIC_API_URL` and exact FastAPI CORS origin, then
  verify the deployed `/health`, spacecraft, images, and timeline endpoints
  from the deployed browser origin. Local live checks do not prove production
  connectivity.
- No deployment provider or configuration is selected; deploy is out of scope.
- External NASA gallery media can be unavailable, delayed, or incomplete.
- API TypeScript interfaces are compile-time expectations, not runtime
  validation. Validate contracts and scientific data provenance in the
  backend review.
- User-facing backend error details are shown for diagnosis. Confirm backend
  errors contain no sensitive data before exposing the service publicly.
- Keep image credits and source links current; recheck NASA's asset-specific
  use guidance if assets are replaced.

## Architecture reference

See [`docs/01_architecture/01_frontend_structure.md`](../docs/01_architecture/01_frontend_structure.md)
for component responsibilities, request flow, design tokens, test organization,
and the Phase 06 verification record.
