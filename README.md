# Voyager Explorer

A public-facing web app for exploring Voyager 1 and Voyager 2 through calculated spacecraft positions, signal travel times, historic images, and mission milestones.

## Project Status

**Local frontend and backend implementation is available.** The FastAPI backend
provides spacecraft, image search, and curated timeline routes. The Next.js
frontend provides spacecraft summaries and details, NASA image search, and the
mission timeline. Public deployment and production route verification remain
pending. See the [backend](docs/03_checklists/00_backend_checklist.md) and
[frontend](docs/03_checklists/01_frontend_checklist.md) checklists.

## Purpose

Make the scale and history of the Voyager missions understandable through an accessible, interactive experience built around official NASA and JPL data sources, without scraping webpages.

The project also provides practical experience with Python backend development, API integration, caching, data normalization, and scientific visualization.

## Minimum Viable Product

- [x] Display separate summary cards for Voyager 1 and Voyager 2.
- [x] Retrieve calculated spacecraft positions from JPL Horizons.
- [x] Show distance from Earth and from the Sun in clearly labeled units.
- [x] Show velocity with its reference frame identified.
- [x] Calculate approximate one-way and round-trip signal travel times.
- [x] Display the position epoch and the time data was last retrieved.
- [x] Provide a small historic image gallery using NASA image search results.
- [x] Add a backend curated timeline of major mission milestones with source links.
- [x] Cache upstream responses and handle temporary service failures.
- [x] Support desktop and mobile layouts.
- [x] Include source attribution and image-specific credits.

## Data Sources

| Source | Use | Starting point |
| --- | --- | --- |
| JPL Horizons | Calculated positions, distances, and velocities | <https://ssd.jpl.nasa.gov/horizons/> |
| NASA Image and Video Library | Historic images and descriptive metadata | <https://images.nasa.gov/> |
| NASA/JPL mission publications | Manually curated mission milestones and updates | <https://science.nasa.gov/mission/voyager/> |
| Planetary Data System | Optional archival science and image exploration | <https://pds.nasa.gov/> |

NASA image search uses `https://images-api.nasa.gov/search` with a
spacecraft-specific query and bounded pagination.

Horizons target identifiers are `-31` for Voyager 1 and `-32` for Voyager 2.
Independent verification of the recorded Voyager 2 numerical values remains
open. See the [data source notes](docs/02_data_sources/00_data_sources.md) for
query conventions and limitations.

Mission webpages are reference material, not an assumed machine-readable status feed. The MVP will use manually curated updates with citations rather than scraping.

## Data Interpretation

### Calculated Positions

Horizons-derived positions are ephemeris calculations, not a live telemetry stream. The interface must identify the calculation epoch and distinguish it from retrieval time. If the display interpolates between sampled positions, label that behavior.

### Reference Frames and Units

Distances and velocities must identify their reference origin and coordinate frame. Earth-relative and Sun-relative values should be requested or derived consistently; they must not be mixed without a defined transformation.

Keep source units in the ingestion layer and normalize values explicitly before display. Suggested display units are kilometers, astronomical units, and kilometers per second. Define whether Earth means its center or a surface observing location.

### Signal Travel Time

For an educational approximation:

```text
one_way_seconds = earth_distance_km / 299792.458
round_trip_seconds = 2 * one_way_seconds
```

This simple calculation ignores motion during transmission and processing or scheduling delays. If using Horizons-provided light-time quantities, document their conventions and avoid applying light-time corrections twice.

### Telemetry and Mission Health

Power, signal strength, and subsystem status are outside the MVP unless an appropriate public data source is verified. Curated health updates must include a publication date and source. Do not present estimated or historic values as current measurements.

## Technology Stack

| Layer | Initial choice | Purpose |
| --- | --- | --- |
| Frontend | Next.js, React, TypeScript | Responsive interface and interactive displays |
| Backend | Python and FastAPI | Upstream requests, normalization, validation, and caching |
| HTTP client | httpx2 | Requests with explicit timeouts and error handling |
| Python tooling | uv | Dependency management and reproducible environments |
| Initial cache | In-memory cache with expiration | Simple development and single-process deployment |
| Optional shared cache | Redis | Consistent caching across multiple backend workers |
| Visualization | Simple 2-D chart initially | Explain relative position and trajectories |
| Later visualization | Three.js or Plotly | Optional interactive 3-D exploration |

An in-memory cache is process-local and resets on restart. Introduce a shared cache only when deployment or usage requires it. Separate image storage is not required initially; use source-provided image URLs where permitted.

## Architecture

The browser interface requests normalized data from FastAPI. The
backend queries official services, validates responses, caches results, and
returns application schemas. The frontend should display values together with
timestamps, units, and source information.

- Keep any required credentials on the server.
- Restrict upstream requests to known services and validated parameters.
- Configure CORS for the deployed frontend origin.
- Use explicit request timeouts; automatic retries have not been added.
- Retain the last successful response when appropriate and clearly label stale data.
- Treat gallery descriptions as untrusted text; do not render raw upstream HTML.

### Backend Routes

| Route | Purpose |
| --- | --- |
| `GET /health` | Backend health check |
| `GET /api/spacecraft` | Normalized summaries for both spacecraft |
| `GET /api/spacecraft/{spacecraft_id}` | Detailed position and travel-time information |
| `GET /api/images` | Filtered Voyager image results with credits |
| `GET /api/timeline` | Curated mission milestones and source links |

The individual spacecraft route accepts `voyager-1` or `voyager-2`; the
combined route can return both successful entries and unavailable entries.
Position responses include epoch, origin, frame, units, retrieval time, source,
and cache status. `/docs` provides the API schemas.

## Repository Structure

See [architecture and structure](docs/01_architecture/00_structure.md).

## Development Setup

### Backend

From `backend/`:

```bash
uv sync
uv run uvicorn voyager_tracker.main:app --reload
```

Use `uv add` when introducing backend dependencies and commit both `pyproject.toml` and `uv.lock`. An activated virtual environment is not required when using `uv run`.

### Frontend

Node.js 20 or newer is required. From `frontend/`:

```bash
npm install
cp .env.example .env.local
npm run typecheck
npm run lint
npm test
npm run test:e2e
npm run build
npm run dev
```

Set `NEXT_PUBLIC_API_URL` in `frontend/.env.local` when the FastAPI backend is
not running at `http://localhost:8000`. The default is safe for local
development. Run the backend before opening `http://localhost:3000`.

`NEXT_PUBLIC_API_URL` is intentionally browser-visible. Never put credentials,
API secrets, or private keys in `NEXT_PUBLIC_*` variables. Credentials belong on
the FastAPI/backend side of the application.

### Frontend Route Map

| Frontend view | Backend route |
| --- | --- |
| Combined spacecraft summary | `GET /api/spacecraft` |
| Voyager 1 or Voyager 2 detail | `GET /api/spacecraft/{spacecraft_id}` |
| NASA image gallery | `GET /api/images` |
| Mission timeline and filters | `GET /api/timeline` |
| General availability | `GET /health` |

The frontend never calls JPL Horizons or NASA Image and Video Library directly.

### Backend Configuration

| Variable | Example | Purpose |
| --- | --- | --- |
| `FRONTEND_ORIGIN` | `http://localhost:3000` | Allowed browser origin for backend CORS |
| `VOYAGER_CACHE_TTL_SECONDS` | `300` | Position-cache lifetime in seconds |
| `VOYAGER_CACHE_MAX_STALE_SECONDS` | `3600` | Maximum age of stale cached positions |
| `NASA_IMAGE_CACHE_TTL_SECONDS` | `900` | Image-search cache lifetime in seconds |

Copy the root `.env.example` to `backend/.env`; existing process environment
variables take precedence. `FRONTEND_ORIGIN` supports comma-separated origins.
Invalid cache values fall back to their defaults. Caches are process-local;
position stale fallback only considers the same spacecraft and epoch key.
Local secret files are excluded from Git.

### Production Configuration

Production deployment should set:

| Setting | Value |
| --- | --- |
| Frontend `NEXT_PUBLIC_API_URL` | Public HTTPS origin of the FastAPI service |
| Backend `FRONTEND_ORIGIN` | Exact HTTPS origin of the deployed Next.js site |

Do not use a wildcard frontend origin or browser-visible secrets. Configure
comma-separated origins only when several intentional frontend origins are
required. After deployment, verify browser CORS preflight and each route:

```text
GET /health
GET /api/spacecraft
GET /api/spacecraft/voyager-1
GET /api/spacecraft/voyager-2
GET /api/images?spacecraft_id=voyager-1&page=1&page_size=12
GET /api/timeline
```

## Build Phases

These are project-wide goals, including the unimplemented frontend and deployment;
the more detailed checklists track backend and frontend progress separately.

### Phase 1 — Verify the Data

- [ ] Confirm Horizons target IDs and supported ephemeris intervals.
- [ ] Retrieve and inspect one response for each spacecraft.
- [ ] Confirm origin, frame, time scale, units, and light-time conventions.
- [ ] Verify NASA image metadata, usable asset URLs, credits, and usage terms.
- [ ] Record representative response fixtures for development.

### Phase 2 — Build the Backend

- [ ] Scaffold FastAPI and configuration.
- [ ] Implement Horizons retrieval and response normalization.
- [ ] Add signal travel-time calculations.
- [ ] Implement expiration-based caching.
- [ ] Add image search and curated timeline loading.
- [ ] Handle upstream errors, missing data, and stale responses.

### Phase 3 — Build the Interface

- [ ] Create spacecraft cards with explicit units and timestamps.
- [ ] Add loading, unavailable, and stale-data states.
- [ ] Build the gallery and timeline.
- [ ] Add accessible navigation and responsive layouts.
- [ ] Add attribution and data interpretation notes.

### Phase 4 — Validate and Deploy

- [ ] Test unit conversions and signal travel-time calculations.
- [ ] Test upstream response parsing using recorded fixtures.
- [ ] Test cache expiration and upstream failure behavior.
- [ ] Compare selected values with the same Horizons query parameters.
- [ ] Check mobile layouts, keyboard access, and text contrast.
- [ ] Select hosting after checking current pricing and runtime constraints.
- [ ] Configure deployment origins, environment variables, and basic logging.

## Future Features

- [ ] “Send a Message” simulation showing approximate reply arrival time.
- [ ] Interactive 2-D trajectory plots.
- [ ] Optional 3-D viewer with clearly explained distance scaling.
- [ ] Historical date selection within supported ephemeris ranges.
- [ ] Comparisons with other spacecraft after verifying data availability.
- [ ] Curated links to archival science datasets.

## MVP Boundaries

The first release excludes live engineering telemetry, spacecraft control, a full solar-system simulator, and user accounts. A focused release should make distances, signal delay, mission history, and source provenance easy to understand.

## Attribution and Usage

This is an independent educational project and is not affiliated with or endorsed by NASA or JPL. Check applicable usage policies and individual image credits, including third-party material. Preserve asset-specific attribution rather than assuming every item has identical rights. Choose a software license separately before publishing the repository.

Suggested footer: “Independent educational project. Data and imagery sources: NASA, JPL, and credited contributors.”
