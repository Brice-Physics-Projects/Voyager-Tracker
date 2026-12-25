# Phase 05 — Atmospheric Animation

Read Phase 00 and confirm Phase 04 acceptance.

## Objective
Enhance the landing page with restrained, purposeful motion without sacrificing performance or accessibility.

## Implementation
- Start with CSS keyframes and transitions: slow starfield drift, subtle twinkling, brief hero entrance, restrained card hover and navbar transitions. Avoid fast parallax, flashing and distracting effects.
- If CSS is insufficient, isolate a lightweight Canvas starfield in `src/components/effects/starfield.tsx`. Use deterministic initial markup, initialize browser-only state after mount, cap pixel density and particle count, cancel animation frames and remove listeners on unmount. Pause work when hidden or offscreen where practical.
- Optional `reveal-on-scroll.tsx` may use Intersection Observer; content must remain visible when JavaScript is unavailable or initialization fails. Clean up observers.
- Respect `prefers-reduced-motion` for CSS and JavaScript effects, including preference changes. Provide pause/stop control for nonessential automatically moving content lasting more than five seconds, or avoid persistent motion. Decorative layers must not capture pointer events or accessibility focus.
- Keep tracker motion minimal. Do not animate telemetry in a way that suggests false precision or live data.
- Avoid Three.js, React Three Fiber and new animation libraries unless separately approved. Do not convert the root layout or whole landing page into a Client Component.
- Compare browser performance and layout stability against phase 04; document observed results rather than claiming unmeasured performance gains.

## Acceptance checklist
- [ ] Motion is subtle and does not obscure content.
- [ ] Reduced-motion and pause behavior verified.
- [ ] No hydration warnings, leaks, interaction interference or unexpected layout shifts.
- [ ] Desktop/mobile behavior and performance reviewed.
- [ ] Existing tests, lint, types and build pass.

## Stop and report
Describe effects, implementation tradeoffs, cleanup and measured/observed performance. Document any new dependencies.

Commit: `feat(frontend): add atmospheric space animations`
