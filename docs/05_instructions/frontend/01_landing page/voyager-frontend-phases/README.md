# Voyager Tracker — Frontend Redesign

After Hours Astrophysics | Incremental implementation package

## Workflow

Place these files in a documentation directory of your choice, such as `docs/frontend/redesign/`. Give Copilot `00_development_standards.md` and the current phase file as context. Ask it to inspect the repository, propose changes, implement only that phase, and stop with a verification report. Review the diff and run the checks yourself before committing on `dev`. Do not begin the next phase until the current acceptance criteria pass.

| File | Purpose |
|---|---|
| 00_development_standards.md | Shared constraints and baseline |
| 01_routing_and_dashboard.md | Preserve dashboard at /tracker |
| 02_design_system.md | Space-themed tokens and typography |
| 03_navigation_and_layout.md | Shared navigation and footer |
| 04_landing_page.md | Public mission landing page |
| 05_animation_and_effects.md | Progressive atmospheric animation |
| 06_verification_and_documentation.md | Final regression and documentation |

## Assumptions

Based on the supplied frontend tree, not a source-code audit. The existing root page assembles the tracker; confirm before moving it. The intended public address is `voyager.afterhoursastrophysics.com`; deployment and DNS are outside this package. The parent portal may not exist yet. Proposed component names are suggestions, not mandatory abstractions. Existing npm scripts must be inspected rather than assumed.

## Target experience

A cinematic landing page at `/`, a data-focused tracker at `/tracker`, shared responsive navigation, and subtle motion. No new scientific pages or backend changes in this release.
