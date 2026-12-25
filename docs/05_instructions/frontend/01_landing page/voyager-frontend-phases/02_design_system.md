# Phase 02 — Space-Themed Design System

Read Phase 00 and confirm Phase 01 acceptance.

## Objective
Establish reusable visual conventions without changing scientific functionality.

## Implementation
Review `src/app/globals.css` and existing Tailwind setup. Introduce semantic CSS custom properties and integrate with existing Tailwind conventions rather than replacing configuration.

| Token | Color | Use |
|---|---|---|
| Deep space | #050810 | Main background |
| Interstellar blue | #0B1324 | Secondary background |
| Orbital slate | #172338 | Surfaces and borders |
| Signal blue | #60A5FA | Links and accents |
| Golden record | #D4AF37 | Restrained secondary accent |
| Starlight | #E2E8F0 | Primary text |
| Distant horizon | #94A3B8 | Secondary text |

- Establish typography, responsive spacing, content widths, focus rings, buttons, surfaces and border conventions. Use existing fonts or `next/font` where appropriate; avoid unnecessary font downloads and dependencies.
- Use editorial headings for the landing page and tabular/monospaced numerals for telemetry where appropriate.
- Maintain readable contrast, visible keyboard focus, responsive sizing and no horizontal overflow. Verify contrast for actual foreground/background combinations, including buttons.
- Apply shared theme to existing tracker without changing data presentation semantics or interaction behavior. Avoid blanket CSS overrides that break existing components.
- Keep dark, cinematic visual identity; avoid excessive neon, gradients and glass effects.

## Acceptance checklist
- [ ] Shared tokens used consistently.
- [ ] Tracker remains readable and functional at desktop and mobile widths.
- [ ] Keyboard focus and contrast verified.
- [ ] Existing tests, lint, types and build pass.

## Stop and report
Summarize tokens and styling changes. No navbar, final landing page or animation implementation yet.

Commit: `feat(frontend): establish space-themed design system`
