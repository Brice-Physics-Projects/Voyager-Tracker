# Voyager Tracker — Backend Checklist

Use this as the backend implementation roadmap. Check an item only after its completion criteria are met. Record troubleshooting, decisions, and session results separately in `docs/99_dev_diary/`.

Spacecraft, image, and timeline routes are implemented; the frontend and
deployment remain unfinished. Use the frontend checklist for interface work and
the open items below for outstanding backend verification.

## 1. Project Foundation

- [x] Initialize the backend project with uv.
- [x] Establish the repository structure basics.
- [x] Configure the `src/voyager_tracker/` Python package.
- [x] Configure Hatchling and the package location in `pyproject.toml`.
- [x] Install FastAPI and Uvicorn.
- [x] Verify that Python can import `voyager_tracker`.
- [x] Create the FastAPI application entry point in `main.py`.
- [x] Start the backend successfully with Uvicorn.
- [x] Confirm `GET /health` returns HTTP 200 and `{"status": "ok"}`.
- [x] Confirm the health route can be executed through `/docs`.
- [x] Confirm Git excludes `.venv/`, local secrets, and Python cache files.
- [x] Commit the dependency configuration and `uv.lock`.

Run development commands from `backend/`:

```bash
uv run uvicorn voyager_tracker.main:app --reload
```

**Completion:** The package imports, the server starts, and the health route responds.

## 2. Tooling and Continuous Integration

Set these up early so every later phase benefits from them.

- [x] Install pytest as a dev dependency (`uv add --dev pytest`).
- [x] Configure pytest in `pyproject.toml` (`testpaths = ["tests"]`).
- [x] Move development-only packages (e.g. `ipython`) from runtime dependencies to the dev group.
- [x] Add ruff for linting and formatting; configure rules in `pyproject.toml` (`[tool.ruff]`).
- [x] Add a type checker: pyright, strict on `src/`, standard on `tests/` (configured in `pyproject.toml`).
- [x] Add a CI workflow (`.github/workflows/backend.yml`) that runs `uv sync --locked`, ruff lint and format checks, pyright, and pytest.
- [x] Confirm the first CI run passes on GitHub.

**Completion:** Tests and lint run identically on a local machine and in CI from the lockfile.

## 3. Verify One Horizons Request

Start with Voyager 1 and a Sun-centered position request. Verify current official API documentation before choosing query parameters.

- [x] Install `httpx2` with `uv add httpx2` (replaced the original `httpx`).
- [x] Create `src/voyager_tracker/services/horizons.py`.
- [x] Confirm the spacecraft target identifier and supported ephemeris dates.
- [x] Choose the query type, reference origin, coordinate frame, time scale, and output units.
- [x] Request a small sample covering one or two epochs.
- [x] Set an explicit HTTP timeout and check the HTTP status.
- [x] Inspect the returned response, including any error reported inside a successful HTTP response.
- [x] Identify the actual ephemeris payload within the response envelope.
- [x] Record units, time conventions, query parameters, and parsing observations in `docs/02_data_sources/00_data_sources.md`.
- [x] Save a representative response as a test fixture (e.g. `backend/tests/fixtures/`) with its query metadata; exclude secrets if any.

**Completion:** A repeatable request returns understood data for Voyager 1. No public application route is required yet.

## 4. Parse and Normalize the Data

- [x] Keep upstream request logic distinct from parsing and calculations; split files only if useful.
- [x] Parse the selected epoch and position values from the actual Horizons payload.
- [x] Define an internal Pydantic model for parsed states in `schemas/` (`SpacecraftState`).
- [x] Expose derived values (distance, speed) with `@computed_field` so they appear in serialized output.
- [x] Define the public response contract; use a separate model when it needs to differ from the internal model.
- [x] Include spacecraft identity, epoch, origin, frame, time scale, units, retrieval time, and source.
- [x] Normalize the fixed sample's Horizons calendar epoch (`A.D. 2026-Oct-19 00:00:00.0000`) into a timezone-aware UTC `datetime`.
- [x] Reject future UT epochs rather than treating uncertain values as definitive UTC.
- [x] Represent Sun-relative distance and speed with explicit names and units.
- [x] Choose a current-time query strategy (e.g. round to the hour for cacheability; stay within supported ephemeris dates) while preserving the fixed sample for tests.
- [x] Reject rows with an unexpected field count or unconvertible numeric values.
- [x] Reject non-finite numeric values and test malformed rows, invalid tables, and API-error responses.
- [x] Handle upstream and parsing failures explicitly; introduce project exception types if needed to distinguish response behavior.
- [x] Compare parsed results with the same query in the Horizons interface or official output.
- [x] Reject incompatible query conventions and validate returned report conventions before fixed scientific metadata.
- [x] Reject derived non-finite magnitudes when finite upstream components overflow.

**Completion:** The service returns a validated application model rather than an unprocessed upstream response.

Future epochs are not supported. Before adding them, preserve the source time scale and uncertainty when future leap seconds are unknown.

## 5. Expose the First Spacecraft Route

- [x] Create a spacecraft router in `api/`.
- [x] Register the router in `main.py`; the unversioned `/api` prefix is selected so frontend URLs are established now.
- [x] Implement `GET /api/spacecraft/{spacecraft_id}` for Voyager 1.
- [x] Constrain `spacecraft_id` with an `Enum` or `Literal` so invalid IDs return 422 and valid options appear in `/docs`.
- [x] Keep request handling in the route and upstream logic in the service.
- [x] Choose sync or async deliberately: the route is synchronous and uses the existing sync service client.
- [x] Consider a shared HTTP client in the app `lifespan`; deferred because current sync service calls create a short-lived client and reuse is not yet a measured need.
- [x] Make upstream calls substitutable in tests; use `Depends` and `app.dependency_overrides` if appropriate.
- [x] Map upstream and parsing failures to controlled responses (502 upstream data/HTTP error, 503 unavailable, 504 timeout) with a consistent `detail` error schema.
- [x] Return the defined response model via `response_model=`.
- [x] Document the endpoint, its reference conventions, and its error responses in `/docs`.
- [x] Verify the endpoint through `/docs`.

**Completion:** A browser request returns normalized Voyager 1 data with source and epoch information.

## 6. Add Earth Distance and Signal Travel Time

- [x] Obtain Earth-relative distance using a documented, consistent Earth-center origin and the same UTC epoch.
- [x] Keep Earth-relative and Sun-relative quantities clearly separated.
- [x] Calculate approximate one-way light time using Earth distance divided by 299792.458 km/s.
- [x] Calculate the approximate round-trip delay as twice the one-way value.
- [x] Label these calculations as geometric approximations that exclude motion during transmission and processing delays.
- [x] No Horizons light-time output is used, so no light-time correction is applied twice.
- [x] Preserve numeric values for the frontend rather than returning only formatted strings.

**Completion:** The response distinguishes Earth and Sun distances and provides interpretable signal-delay values.

## 7. Add Voyager 2 and Combined Summaries

- [x] Extend spacecraft configuration to include Voyager 2.
- [x] Reuse request and parsing logic through shared spacecraft and report functions.
- [ ] Independently verify recorded Voyager 2 values using the same query conventions.
- [x] Implement `GET /api/spacecraft` for both summaries.
- [x] Report partial failure by returning successful spacecraft entries plus explicit unavailable entries.

**Completion:** Both spacecraft are available individually and through a documented summary route.

## 8. Add Caching and Failure Handling

- [x] Add a configurable expiration time for the initial in-memory cache (`VOYAGER_CACHE_TTL_SECONDS`, 300 seconds).
- [x] Include spacecraft ID and query epochs in cache keys so origins and epochs cannot collide.
- [x] Distinguish the position epoch, original retrieval time, and cache expiration in the response.
- [x] Cache successful, validated results rather than error payloads.
- [x] Add a process-local lock to prevent concurrent cache refreshes.
- [x] Add bounded stale fallback (`VOYAGER_CACHE_MAX_STALE_SECONDS`, 3600 seconds) and expose `cache_status`.
- [x] Return controlled errors when no usable cached data exists.
- [x] Handle upstream timeouts, HTTP errors, API-level errors, and parsing failures.
- [x] Bounded retries are not added; two-request refreshes and existing transient error handling remain sufficient.
- [x] `Cache-Control` is deferred as optional; the server-side TTL is explicit in cache fields.
- [x] Keep `/health` independent of upstream services.
- [x] Log failed refreshes without credentials or response payload dumps.
- [ ] **[BE-AUD-009] [Medium]** Narrow stale fallback to recognized upstream/parsing failures; unexpected application exceptions must propagate.

**Completion:** Repeated requests use the cache, and upstream failures produce predictable results. Redis is optional and should wait until a shared cache is needed.

## 9. Prepare the Frontend Connection

- [x] Centralize backend environment parsing in `core/config.py`; no `pydantic-settings` dependency is needed.
- [x] Configure CORS for `FRONTEND_ORIGIN` (comma-separated origins supported).
- [x] Document environment variables and defaults.
- [x] Add a safe `.env.example` without credentials.
- [x] Keep the HTTP response schema consistent and document any changes.
- [ ] Verify the chosen frontend request path can read the spacecraft endpoint after a frontend is created.

**Completion:** The frontend can request spacecraft data using the intended local architecture.

## 10. Add the Image Gallery Service

- [x] Inspect the NASA Image and Video Library response shape and preserve available `secondary_creator` credits and source links.
- [ ] Verify asset-specific credits and usage terms before displaying or reusing images.
- [x] Implement constrained Voyager image search in a separate NASA Images service.
- [x] Resolve usable image and thumbnail URLs from `links` entries.
- [x] Normalize titles, descriptions, dates, image URLs, source links, centers and credits.
- [x] Return bounded results with validated `page` and `page_size` values.
- [x] Cache NASA results independently of spacecraft positions.
- [x] Skip unusable items and preserve optional absent metadata as `null`.
- [x] Expose `GET /api/images` with a Pydantic response model.

**Completion:** The gallery route returns usable image results with available attribution. Relevance and asset-specific usage terms require review. Separate image storage is not required initially.

## 11. Add the Mission Timeline

- [x] Define a milestone schema with spacecraft, date, title, description, and source URL.
- [x] Curate initial mission milestones with NASA Voyager timeline source links.
- [ ] Verify each curated milestone and date against its cited source and record the review.
- [x] Package timeline data inside `src/voyager_tracker/data/` for Hatchling inclusion.
- [x] Load data with `importlib.resources`, not paths relative to the terminal working directory.
- [x] Validate records and chronological ordering.
- [x] Expose `GET /api/timeline` with optional spacecraft filtering.

**Completion:** The timeline endpoint returns validated, sourced milestones locally and in the deployment layout.

## 12. Verify Behavior as Features Are Added

Do these checks alongside the relevant phases; do not defer all validation until the end.

- [x] Test the health route (status, body, content type, method).
- [x] Test derived distance and speed values and their serialization.
- [x] Test unit conversions and signal-delay calculations with known inputs.
- [x] Test Horizons parsing against representative fixtures, including malformed and API-error responses.
- [x] Test route validation and response schemas with upstream calls mocked (e.g. `app.dependency_overrides` or `httpx2.MockTransport`).
- [x] Test that upstream failures return the documented status codes and error schema.
- [x] Test cache hits, expiration, and upstream failure behavior; test stale limits if fallback is implemented.
- [x] Test partial failures for the combined spacecraft endpoint.
- [ ] **[BE-AUD-007] [High]** Independently compare recorded Voyager 2 Sun/Earth numeric components against official Horizons output and document the evidence. The fixture's verification metadata is not substantiated by its numeric test; the historical audit resolution checkbox is not sufficient evidence.
- [x] Verify CORS allowed/denied behavior with explicitly constructed app environments.
- [x] Test gallery normalization and timeline validation.
- [x] Keep routine tests independent of live NASA/JPL availability.
- [ ] Document a separate manual live-data verification procedure.
- [ ] **[BE-AUD-006]** Before refreshing a fixture, validate the captured ephemeris table and expected sample rows and preserve the existing fixture on failure.
- [ ] **[BE-AUD-013] [Low]** Validate captured ephemeris candidates before replacing fixtures and preserve the existing fixture on failure.
- [ ] Run the relevant checks before each completed feature is committed.

**Completion:** Core calculations, parsing, and failure behavior have repeatable checks.

## 13. Prepare Deployment

- [ ] Select hosting after verifying current pricing and Python runtime support.
- [ ] Configure deployment to use `backend/` as its project directory.
- [ ] Install reproducibly from the lockfile without dev dependencies (`uv sync --locked --no-dev`).
- [ ] Configure the production start command without `--reload`.
- [ ] Bind to the host and port required by the hosting platform.
- [ ] If behind a proxy, configure Uvicorn `--proxy-headers` and `--forwarded-allow-ips`.
- [ ] Set production origins and configuration values.
- [ ] Decide whether `/docs` and `/openapi.json` are public in production.
- [ ] Confirm curated data and required package files are included in the built package.
- [ ] Understand that an in-memory cache is separate for each worker and resets on restart.
- [ ] Verify public health, spacecraft, image, and timeline routes.
- [ ] Confirm logs and error responses are useful without exposing internals.
- [x] **[BE-AUD-005]** Update README backend status, dependency names, and startup command to match the implemented package.
- [ ] Update the project documentation with actual setup and deployment commands.

**Completion:** The deployed backend supports the frontend and handles unavailable upstream services predictably.

## Ongoing Documentation

- [ ] Add a dated diary entry in `docs/99_dev_diary/` after each substantive work session.
- [ ] Update `docs/01_architecture/00_structure.md` when the current design changes.
- [ ] Update `docs/02_data_sources/00_data_sources.md` when API conventions or source assumptions are verified.
- [ ] Update this checklist as work is completed or scope changes.

## Immediate Next Action

Begin **Phase 12** cross-cutting verification or **Phase 13** deployment preparation; frontend implementation can proceed separately.
