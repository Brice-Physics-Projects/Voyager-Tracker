# Frontend Structure

The current frontend is a Next.js, React, and TypeScript application located in
`frontend/`. It consumes normalized data from the FastAPI backend and does not
call JPL Horizons or NASA upstream services directly.

## Current Frontend Layout

```text
frontend/
├── .env.example
├── .nvmrc
├── README.md
├── e2e/
│   └── app.spec.ts
├── public/
│   ├── file.svg
│   ├── globe.svg
│   ├── next.svg
│   ├── vercel.svg
│   └── window.svg
├── src/
│   ├── app/
│   │   ├── favicon.ico
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── components/
│   │   ├── image-gallery.test.tsx
│   │   ├── image-gallery.tsx
│   │   ├── request-state.test.tsx
│   │   ├── request-state.tsx
│   │   ├── spacecraft-card.test.tsx
│   │   ├── spacecraft-card.tsx
│   │   └── timeline.tsx
│   ├── lib/
│   │   ├── api.test.ts
│   │   ├── api.ts
│   │   ├── backend-config.test.ts
│   │   ├── backend-config.ts
│   │   ├── format.test.ts
│   │   ├── format.ts
│   │   ├── request-state.test.ts
│   │   ├── request-state.ts
│   │   ├── timeline.test.ts
│   │   └── timeline.ts
│   └── types/
│       ├── api.test.ts
│       └── api.ts
├── eslint.config.mjs
├── next.config.ts
├── package.json
├── package-lock.json
├── playwright.config.ts
├── tsconfig.json
└── vitest.config.ts
```

## Directory and File Responsibilities

- `src/app/` contains Next.js App Router layouts, global styles, and the main
  route.
- `src/components/` contains the spacecraft cards, NASA image gallery, mission
  timeline, loading states, and failure states.
- `src/lib/` contains backend configuration, typed fetch logic, formatting,
  request error classification, and focused unit tests.
- `src/types/` contains TypeScript contracts matching the FastAPI response
  schemas.
- `public/` contains static assets available through the Next.js public path.
- `e2e/` contains Playwright browser tests.
- `package.json` and `package-lock.json` define npm scripts and reproducible
  dependencies.
- `.env.example` documents the browser-visible backend API base URL. Secrets
  must not be placed in `NEXT_PUBLIC_*` values.
- `next.config.ts`, `tsconfig.json`, `eslint.config.mjs`,
  `vitest.config.ts`, and `playwright.config.ts` contain framework, language,
  linting, unit-test, and browser-test configuration.

Generated directories such as `node_modules/`, `.next/`, coverage reports,
Playwright reports, and TypeScript build metadata are excluded from this
source layout.
