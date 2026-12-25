# Phase 04 — Public Mission Landing Page

Read Phase 00 and confirm Phase 03 acceptance.

## Objective
Create an immersive public landing page that introduces the Voyager missions and leads visitors to the existing tracker.

## Implementation
Use `src/app/page.tsx` as a Server Component where possible. Introduce focused kebab-case components under `src/components/landing/` only as needed.

### Hero (`hero-section.tsx`)
Full-width deep-space composition with Voyager imagery, dark overlay and responsive editorial typography. Heading: **Humanity's Journey Into Interstellar Space**. Include concise supporting text and a prominent Launch Tracker link to `/tracker`. Reserve space for the animated starfield in phase 05; static design must work independently.

### Mission overview (`mission-overview.tsx`)
Explain the 1977 launches, outer solar system exploration and journeys beyond the heliosphere. Verify scientific facts against authoritative NASA/JPL mission sources and attribute them. Distinguish interstellar space from leaving the entire solar system.

### Mission statistics (`mission-statistics.tsx`)
Use verified static facts such as two spacecraft and launch year 1977. Do not fabricate live data, imply a live communications status or duplicate tracker API requests.

### Spacecraft previews (`spacecraft-preview.tsx`)
Two visually distinct cards introducing Voyager 1 and Voyager 2. Link to `/tracker`; do not create dead spacecraft detail links. These cards are not replacements for existing telemetry components.

### Closing CTA (`tracker-cta.tsx`)
Invite visitors to explore the tracker, with a clear internal link.

### Assets and metadata
Use optimized local assets under `public/images/` with meaningful subdirectories. Prefer verified NASA/JPL imagery; record source URL, credit, usage restrictions and any modifications. Do not use agency logos without appropriate permission or imply endorsement. Use `next/image` where appropriate with correct dimensions, responsive sizes and alt text; prioritize only critical hero imagery. Remove unused starter assets only after checking references. Set route metadata and social sharing metadata using existing conventions; avoid unverified production URLs.

## Acceptance checklist
- [ ] All sections render at `/` and CTA links work.
- [ ] Scientific facts and imagery provenance documented.
- [ ] No upstream requests or unnecessary tracker fetches from landing page.
- [ ] Responsive, readable and accessible static experience.
- [ ] Tracker regression, tests, lint, types and build pass.

## Stop and report
Provide screenshots at desktop and mobile sizes, asset inventory and verification results. Do not introduce complex animation yet.

Commit: `feat(frontend): implement Voyager mission landing page`
