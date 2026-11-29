# Voyager Tracker - Frontend Checklist

Use this checklist for the frontend implementation roadmap. The backend is the source of
normalized data and should not be bypassed by browser-side upstream API calls.

## 1. Scaffold the Frontend

- [ ] Create the frontend project with Next.js, React, and TypeScript.
- [ ] Use a repository structure that separates routes/pages, reusable components, API
      types, API calls, formatting utilities, and tests.
- [ ] Configure a package manager and commit its lockfile.
- [ ] Add a script for local development, linting, type checking, formatting, tests, and
      production builds.
- [ ] Add safe environment configuration for the backend base URL.
- [ ] Create a local setup section in the README with actual commands.

**Completion:** The frontend installs, starts locally, and produces a successful
production build.

## 2. Define API Configuration and Types

- [ ] Centralize the backend base URL, defaulting to `http://localhost:8000`.
- [ ] Define TypeScript types for spacecraft responses, combined summaries, image
      responses, and timeline responses.
- [ ] Include spacecraft, state epoch, retrieval time, cache status, cache expiration,
      provenance, frame, units, origin, Earth distance, and light-time fields.
- [ ] Preserve numeric values from the backend rather than formatting them in the API
      layer.
- [ ] Use `voyager-1` and `voyager-2` as spacecraft route identifiers.
- [ ] Model `detail` error responses from the backend consistently.

**Completion:** API calls are strongly typed and frontend data assumptions match the
FastAPI response schemas.

## 3. Connect to the Backend

- [ ] Implement a typed fetch client for the same-origin or configured backend URL.
- [ ] Set explicit request timeouts or surface timeout failures predictably.
- [ ] Verify browser CORS against `FRONTEND_ORIGIN`.
- [ ] Implement `GET /health` only as a general availability check.
- [ ] Implement `GET /api/spacecraft/{spacecraft_id}` for individual spacecraft.
- [ ] Implement `GET /api/spacecraft` for both spacecraft summaries.
- [ ] Implement `GET /api/images` with spacecraft, page, and page size parameters.
- [ ] Implement `GET /api/timeline` with optional spacecraft filtering.
- [ ] Verify a real browser request against the running FastAPI application.

**Completion:** All MVP frontend data areas can retrieve live or explicitly mocked
backend responses through the documented routes.

## 4. Handle Loading and Failure States

- [ ] Add loading states that do not imply live telemetry while requests are pending.
- [ ] Display a controlled unavailable state for 503 responses.
- [ ] Display a controlled upstream error state for 502 responses.
- [ ] Display a controlled timeout state for 504 responses.
- [ ] Render combined-endpoint partial failures without hiding successful spacecraft
      entries.
- [ ] Display `cache_status="stale"` clearly as stale data rather than current data.
- [ ] Show cache expiration only as server metadata, not as a spacecraft state epoch.
- [ ] Prevent stale or failed requests from being presented as successful unverified
      telemetry.

**Completion:** Users can distinguish loading, success, partial success, unavailable,
upstream failure, timeout, and stale cached data.

## 5. Build the Spacecraft Views

- [ ] Create separate summary cards for Voyager 1 and Voyager 2.
- [ ] Display the spacecraft name, position epoch, and retrieval timestamp separately.
- [ ] Label Sun distance and speed with `km` and `km/s`.
- [ ] Label Earth distance with Earth center and `km`.
- [ ] Display geometric one-way and round-trip signal times in seconds or justified
      human-readable units.
- [ ] Label signal times as geometric approximations and explain that spacecraft motion
      and processing delays are excluded.
- [ ] Display reference frame, origin, time scale, units, source, and correction.
- [ ] Show the spacecraft position epoch as ephemeris data, not as live engineering
      telemetry.
- [ ] Support both a detailed view and the combined summary view.

**Completion:** Voyager cards present scientifically labeled data without mixing origins,
units, epochs, or retrieval timestamps.

## 6. Build the Image Gallery

- [ ] Render bounded NASA image results with thumbnails and usable larger image links.
- [ ] Display each asset's title, description, date, center, NASA ID, credit, and source
      link.
- [ ] Preserve asset-specific attribution; do not assume every image has identical usage
      terms.
- [ ] Render descriptions as text, never as raw upstream HTML.
- [ ] Handle absent descriptions, dates, credits, thumbnails, and image links.
- [ ] Add validated next/previous pagination or a bounded load-more interaction.
- [ ] Use separate query state for Voyager 1 and Voyager 2 gallery results.
- [ ] Link collection/source items to the upstream NASA asset rather than copying
      attribution assumptions.

**Completion:** The gallery displays usable NASA assets with provenance and defensive
handling of incomplete metadata.

## 7. Build the Mission Timeline

- [ ] Render chronological milestones from `/api/timeline`.
- [ ] Add filters for all milestones, Voyager 1, and Voyager 2.
- [ ] Display spacecraft, date, title, description, and source URL.
- [ ] Open source links safely and visibly.
- [ ] Preserve historical event dates without presenting them as current status.
- [ ] Add clear empty and unavailable states.
- [ ] Keep milestone order chronological.

**Completion:** The timeline is sourced, readable, and clearly separated from live
position and telemetry data.

## 8. Responsive Layout and Accessibility

- [ ] Create a responsive desktop and mobile layout.
- [ ] Use semantic headings, landmarks, lists, and navigation.
- [ ] Provide keyboard-accessible cards, filters, links, pagination, and media controls.
- [ ] Preserve visible focus indicators.
- [ ] Meet text and control contrast requirements.
- [ ] Provide meaningful alternative text for gallery images.
- [ ] Do not rely on color alone for stale, unavailable, or partial-failure states.
- [ ] Do not use animation to communicate scientific measurements or reduce access to
      data.
- [ ] Verify layouts at narrow and wide viewport widths.

**Completion:** Core workflows are usable with keyboard navigation and on mobile and
desktop layouts.

## 9. Formatting and Interpretation

- [ ] Format kilometers and kilometers per second with explicit units.
- [ ] Use locale-aware number formatting without changing the underlying numeric values.
- [ ] Format UTC timestamps explicitly and identify that the values are UTC.
- [ ] Convert timestamps for display only; preserve source epoch and retrieval values in
      API state.
- [ ] Explain that Horizons positions are calculated ephemeris values, not live telemetry.
- [ ] Add source attribution for JPL Horizons and NASA Image and Video Library assets.
- [ ] Do not present power, signal strength, subsystem status, or engineering telemetry
      unless a verified source is implemented.

**Completion:** Formatted values are understandable and remain scientifically
traceable to the backend response.

## 10. Testing

- [ ] Add unit tests for numeric formatting, timestamp labeling, and stale-data labels.
- [ ] Add component tests for spacecraft cards, partial summaries, and unavailable states.
- [ ] Add gallery tests for missing metadata and bounded pagination.
- [ ] Add timeline tests for filtering and chronological rendering.
- [ ] Mock individual and combined spacecraft responses with no live NASA/JPL dependency.
- [ ] Test 502, 503, 504, invalid IDs, malformed data, and partial-failure responses.
- [ ] Add browser tests for the key route and a narrow viewport.
- [ ] Verify CORS through a real browser, not only backend unit tests.
- [ ] Add tests for keyboard navigation and accessible names where tooling is available.

**Completion:** The frontend has deterministic tests for successful, unavailable, stale,
partial, malformed, and pagination states.

## 11. Documentation and Deployment Readiness

- [ ] Document local frontend setup and the required backend URL.
- [ ] Document environment variables and never place secrets in browser-exposed variables.
- [ ] Add a safe `.env.example` for frontend configuration if environment variables are used.
- [ ] Document which route supplies each frontend view.
- [ ] Add source and attribution notes to the interface and project documentation.
- [ ] Update the README to replace planning language with actual scaffold and commands.
- [ ] Verify production frontend origin configuration against backend CORS settings.
- [ ] Select hosting only after checking current pricing and runtime support.
- [ ] Configure production API base URL and no development-only reload behavior.
- [ ] Verify deployed health, spacecraft, image, and timeline requests.

**Completion:** A reader can run, test, interpret, and deploy the frontend with accurate
configuration and provenance information.

## Immediate Next Action

Scaffold the Next.js/React/TypeScript frontend, centralize the backend API base URL,
and connect one detailed spacecraft view before building the gallery and timeline.
