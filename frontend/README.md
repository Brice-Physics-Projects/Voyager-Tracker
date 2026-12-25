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
| `/`        | Temporary landing introduction       |
| `/tracker` | Scientific Voyager Tracker dashboard |

The shared layout provides primary navigation and project/source attribution.
