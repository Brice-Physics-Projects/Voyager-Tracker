# Architecture and Structure

The backend exposes normalized Voyager data through FastAPI. A Next.js frontend is
planned but has not been scaffolded. See the backend and frontend checklists for
remaining implementation and verification work.

## Current Repository Layout

```text
voyager_tracker/
├── README.md
├── .env.example
├── backend/
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── scripts/
│   │   └── capture_horizons_fixture.py
│   ├── src/voyager_tracker/
│   │   ├── main.py
│   │   ├── api/          # spacecraft, images, timeline routes
│   │   ├── core/         # configuration
│   │   ├── data/         # package-local curated timeline.json
│   │   ├── schemas/      # response and data models
│   │   └── services/     # Horizons, NASA Images, timeline
│   └── tests/
│       ├── api/
│       ├── schemas/
│       ├── services/
│       ├── fixtures/horizons/
│       └── conftest.py
└── docs/
    ├── 00_overview/
    ├── 01_architecture/
    ├── 02_data_sources/
    ├── 03_checklists/
    ├── 04_audit_reports/
    └── 99_dev_diary/
```

The local `frontend/` and root `data/` directories are empty; neither is an
implemented application or a source for the timeline. The timeline is loaded from
the Python package with `importlib.resources`; inclusion in a built and installed
wheel remains to be verified.

## Data Flow

- `/health` checks the backend without requesting upstream services.
- `/api/spacecraft/{spacecraft_id}` requests matching Sun- and Earth-centered
  Horizons states; `/api/spacecraft` returns successes and unavailable entries
  for both spacecraft. The backend calculates geometric signal-delay estimates.
- `/api/images` searches NASA Images for one spacecraft with bounded pagination.
- `/api/timeline` reads validated, chronological local milestones and supports
  optional spacecraft filtering.
- Position and image responses use separate process-local caches. Position
  responses expose retrieval, expiration, and current/stale metadata. See the
  [data source notes](../02_data_sources/00_data_sources.md) for conventions and
  limitations.

The intended browser frontend will consume the backend rather than call upstream
services directly. CORS is configured for the allowed frontend origins; a real
browser connection remains to be verified.
