# Voyager Tracker – Landing Page, Navigation and Visual Identity

## Objective

Enhance the existing Voyager Tracker frontend by developing an immersive, professional, space-themed landing page, reusable navigation, shared footer and consistent visual identity.

Voyager Tracker is an independent scientific application operating under the **After Hours Astrophysics** parent brand.

The existing Next.js frontend and FastAPI backend integration are functional. Preserve all existing scientific functionality, API contracts, request handling and testing infrastructure.

## 1. Review Existing Architecture

Review the current frontend structure and implementation before making changes.

The existing application includes:

- Next.js App Router.
- React and TypeScript.
- Tailwind CSS.
- Centralized backend configuration in `src/lib/backend-config.ts`.
- Typed API client in `src/lib/api.ts`.
- TypeScript API contracts in `src/types/api.ts`.
- Spacecraft cards.
- NASA image gallery.
- Mission timeline.
- Request loading and failure states.
- Vitest unit tests.
- Playwright end-to-end tests.

Preserve these established responsibilities.

Maintain the existing kebab-case file naming convention and colocated unit-testing conventions.

Do not duplicate the backend configuration, API client or TypeScript contracts.

The frontend must continue consuming normalized data from the FastAPI backend. It must not communicate directly with JPL Horizons or NASA upstream services.

## 2. Application Routing

Establish the following routes using the Next.js App Router:

| Route | Responsibility |
| --- | --- |
| `/` | New public landing page |
| `/tracker` | Existing functional Voyager Tracker dashboard |

Relocate the existing dashboard functionality to `src/app/tracker/page.tsx`, preserving its existing components and behavior.

Update imports and tests as necessary.

Do not redesign or replace the scientific dashboard during this phase except where required to integrate the shared visual identity.

Use `src/app/layout.tsx` to establish the shared application layout.

## 3. Frontend Organization

Introduce the following directories where justified:

- `src/components/layout/`
- `src/components/landing/`
- `src/components/effects/`
- `src/config/`
- `public/images/backgrounds/`
- `public/images/spacecraft/`
- `public/images/branding/`

Preserve the existing scientific components, `src/lib/` and `src/types/` architecture.

Create only files with an implemented responsibility. Avoid empty directories, placeholder modules and speculative abstractions.

## 4. Visual Identity

Establish a cinematic, scientifically credible space theme inspired by professional space mission websites.

Use the following suggested design palette:

| Design token | Color |
| --- | --- |
| Deep Space | `#050810` |
| Interstellar Blue | `#0B1324` |
| Orbital Slate | `#172338` |
| Signal Blue | `#60A5FA` |
| Golden Record | `#D4AF37` |
| Starlight | `#E2E8F0` |
| Distant Horizon | `#94A3B8` |

Implement reusable design tokens through CSS custom properties and the existing Tailwind CSS configuration.

Establish consistent typography, spacing, surface colors, borders, shadows and responsive behavior.

The landing page should be cinematic and immersive. The tracker should remain scientific, structured and data-oriented.

Avoid generic SaaS styling, excessive gradients, excessive glassmorphism and distracting neon effects.

## 5. Shared Navigation

Develop reusable navigation components under `src/components/layout/`.

The navbar shall include:

- Voyager Tracker branding.
- A suitable spacecraft, satellite or orbital icon.
- Subtle After Hours Astrophysics attribution.
- Home link.
- Live Tracker link.
- Active route indication.
- Responsive mobile navigation.
- Accessible keyboard navigation.
- Appropriate hover and focus states.

Use a dark, translucent background with subtle backdrop blur.

Consider a sticky navigation bar that becomes more opaque when scrolling.

Centralize navigation definitions in `src/config/navigation.ts`.

Use Next.js Link components for internal navigation.

Do not introduce links to nonexistent pages.

Design the navigation so additional scientific pages can be added easily in future development phases.

## 6. Landing Page

Develop a dedicated public landing page using reusable components.

### 6.1 Hero Section

Create an immersive, full-width hero section featuring:

- Deep-space imagery.
- A subtle animated starfield.
- Voyager spacecraft imagery where appropriate.
- A prominent heading: **Humanity's Journey Into Interstellar Space**.
- Concise supporting text.
- A primary call to action labeled **Launch Tracker**, linking to `/tracker`.

Use responsive typography and maintain sufficient contrast between text and background imagery.

The hero section should create a strong first impression without interfering with performance or accessibility.

### 6.2 Mission Overview

Introduce the Voyager missions and their scientific significance.

Include concise, scientifically accurate information about:

- Voyager 1.
- Voyager 2.
- The 1977 mission launches.
- Exploration of the outer solar system.
- Interstellar space.
- The continuing scientific significance of the missions.

Use verified mission information and appropriate source attribution.

### 6.3 Mission Statistics

Create a visually engaging mission statistics section.

Initially use verified static mission facts.

Do not fabricate live telemetry or duplicate the existing dashboard API requests.

Design the component so dynamic statistics can be incorporated in a later phase.

### 6.4 Spacecraft Preview

Create visually distinct preview cards for Voyager 1 and Voyager 2.

Include:

- Spacecraft or mission imagery.
- Spacecraft name.
- Concise mission description.
- Distinct visual accents.
- Navigation to the existing tracker.

These are introductory landing page components, not replacements for the existing scientific spacecraft cards.

### 6.5 Tracker Call to Action

Include a dedicated section encouraging visitors to explore the scientific tracker.

## 7. Atmospheric Effects and Animation

Introduce subtle animation that reinforces the space theme.

Consider:

- Slowly moving starfields.
- Subtle star twinkling.
- Gentle hero text entrance.
- Scroll-triggered section reveals.
- Spacecraft preview hover effects.
- Subtle communication signal pulses.

Prefer CSS animations and transitions.

Use lightweight Canvas rendering only if justified.

Keep interactive effects isolated within focused Client Components.

Ensure that animations:

- Respect `prefers-reduced-motion`.
- Do not interfere with text readability.
- Do not introduce unnecessary layout shifts.
- Do not block user interaction.
- Do not cause hydration errors.
- Do not introduce significant performance degradation.

If using Canvas or JavaScript animation loops, ensure appropriate cleanup when components unmount.

Do not introduce Three.js or complex 3D visualization during this phase.

Evaluate and document any new dependency before installation.

## 8. Shared Footer

Develop a reusable footer containing:

- Voyager Tracker branding.
- After Hours Astrophysics attribution.
- Links to existing application pages.
- NASA and JPL data-source attribution.
- An independent-project disclaimer indicating that Voyager Tracker is not an official NASA website.

Do not introduce broken or placeholder links.

The After Hours Astrophysics parent domain is planned as `afterhoursastrophysics.com`. The parent website may not yet be operational, so do not require it for application functionality.

## 9. Next.js Best Practices

Use Next.js capabilities intentionally:

- App Router and shared layouts.
- Server Components by default.
- Focused Client Components for interactive behavior.
- Next.js Image optimization where appropriate.
- Next.js Font optimization.
- Next.js Metadata API.
- Semantic HTML.
- Responsive rendering.
- Route-specific loading and error states where justified.

Preserve the existing request-state components and error classification.

Route-level loading and error boundaries should complement, rather than replace, existing scientific data loading and error handling.

Avoid converting the entire landing page or root layout into a Client Component.

## 10. Static Assets

Replace unnecessary default Next.js branding and starter assets when no longer referenced.

Introduce appropriate spacecraft imagery, space backgrounds and application branding.

Prefer authoritative NASA and JPL imagery where suitable.

Verify image usage rights, required attribution and any restrictions associated with logos or third-party content.

Optimize image sizes for web delivery.

Do not use unverified external image URLs or unnecessary third-party runtime dependencies.

## 11. Testing and Regression Verification

Preserve and update the existing Vitest and Playwright testing infrastructure.

Review `e2e/app.spec.ts` and update existing dashboard tests to reflect the `/tracker` route.

Add focused navigation and landing page tests as appropriate.

Verify:

- Landing page renders at `/`.
- Existing dashboard renders at `/tracker`.
- Existing spacecraft data loads correctly.
- Mission timeline remains functional.
- NASA image gallery remains functional.
- Existing loading and error states remain functional.
- Navigation links work correctly.
- Active route indication works correctly.
- Mobile navigation opens and closes correctly.
- Keyboard navigation is accessible.
- Reduced-motion behavior is supported.
- No unexpected horizontal overflow occurs.
- No broken links or images are introduced.
- No browser console errors or hydration warnings occur.

Test representative desktop, tablet and mobile viewport sizes.

Run all applicable existing verification commands:

- ESLint.
- TypeScript type checking.
- Vitest unit tests.
- Playwright end-to-end tests.
- Next.js production build.

Use the existing npm scripts and testing configuration.

## 12. Scope Restrictions

Do not:

- Modify the Python backend.
- Change FastAPI response schemas.
- Replace the existing API client.
- Duplicate backend configuration.
- Call NASA or JPL upstream services directly from the frontend.
- Remove existing scientific functionality.
- Introduce authentication or databases.
- Implement additional scientific pages.
- Introduce unnecessary dependencies.
- Fabricate spacecraft measurements.
- Implement complex 3D visualizations.
- Introduce deployment-specific changes without justification.

## 13. Documentation and Completion

Update the frontend README and existing frontend architecture documentation to reflect the implemented structure and routes.

Document:

- Files created.
- Files modified.
- Architectural decisions.
- New dependencies, if any.
- Image sources and attribution.
- Verification results.
- Known limitations.
- Remaining development opportunities.

Implement the redesign incrementally and preserve the existing project conventions.

The completed application should provide an immersive public landing page and a fully functional scientific tracker under a consistent After Hours Astrophysics visual identity.