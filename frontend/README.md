# Voyager Tracker Frontend

Next.js, React, and TypeScript interface for the Voyager Tracker FastAPI backend.

## Local setup

Node.js 22.22.2 and npm 10.x are required.

```bash
npm install
cp .env.example .env.local
npm run dev
```

Start the backend at `http://localhost:8000`, then open
`http://localhost:3000`.

Set `NEXT_PUBLIC_API_URL` in `.env.local` to another HTTP(S) backend URL. Its
default is `http://localhost:8000`.

## Environment safety

Variables prefixed with `NEXT_PUBLIC_` are exposed to browser code. Do not
store credentials or secrets in them. Credentials belong on the FastAPI/backend
side of the application.

## Quality checks

```bash
npm run format:check
npm run typecheck
npm run lint
npm test
npm run test:e2e
npm run build
```

The Playwright configuration starts FastAPI and Next.js automatically and
requires Google Chrome or a compatible Playwright browser install.

## Backend routes

| Frontend view                | Route                                 |
| ---------------------------- | ------------------------------------- |
| Combined spacecraft cards    | `GET /api/spacecraft`                 |
| Individual spacecraft card   | `GET /api/spacecraft/{spacecraft_id}` |
| Image gallery                | `GET /api/images`                     |
| Mission timeline             | `GET /api/timeline`                   |
| General backend availability | `GET /health`                         |

The browser uses only normalized backend responses. It does not contact JPL or
NASA upstream services directly.

## Application routes

| Route      | Purpose                              |
| ---------- | ------------------------------------ |
| `/`        | Public Voyager mission landing page  |
| `/tracker` | Scientific Voyager Tracker dashboard |

The shared layout provides primary navigation and project/source attribution.
The landing page is server-rendered, uses static historical facts, and does not
request backend data.

## Landing page imagery and sources

| Asset                                                             | NASA/JPL source and credit                                                                                    | Depiction                                     |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | --------------------------------------------- |
| `public/images/backgrounds/voyager-deep-space-artist-concept.jpg` | [PIA21839](https://www.jpl.nasa.gov/images/pia21839-voyager-in-deep-space-artist-concept/) — NASA/JPL-Caltech | Artist's concept; not a spacecraft photograph |
| `public/images/spacecraft/voyager-1-launch.jpg`                   | [PIA17464](https://www.jpl.nasa.gov/images/pia17464-voyager-1-launch-1977/) — NASA/KSC                        | Voyager 1 launch photograph                   |
| `public/images/spacecraft/voyager-2-launch.jpg`                   | [PIA21744](https://www.jpl.nasa.gov/images/pia21744-voyager-2-launch/) — NASA/JPL-Caltech                     | Voyager 2 launch photograph                   |

The images are served locally through `next/image`; the downloaded NASA Image
and Video Library JPEGs are unmodified. Visible credits are shown with the
images. NASA content is generally reusable for informational purposes when
NASA is acknowledged, subject to the [NASA media usage guidelines](https://www.nasa.gov/nasa-brand-center/images-and-media/)
and any asset-specific restrictions. No NASA insignia is used, and the site
does not imply NASA endorsement.

Mission facts are checked against the [NASA Voyager mission overview](https://science.nasa.gov/mission/voyager/mission-overview/),
[NASA Voyager interstellar mission](https://science.nasa.gov/mission/voyager/interstellar-mission/),
and [NASA Voyager fast facts](https://science.nasa.gov/mission/voyager/fast-facts/).
The tracker distinguishes calculated ephemeris positions from direct
spacecraft telemetry; no changing distances, speeds, or signal times appear on
the landing page.
