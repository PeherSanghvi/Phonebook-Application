# Phonebook Frontend

Vue 3 frontend for the Phonebook application.

## Tech Stack

- Vue 3
- Vite
- Pinia
- Vue Router
- Axios
- Tailwind CSS
- Vitest

## Prerequisites

- Node.js 20+
- npm

## Setup

```bash
cd frontend
npm install
cp .env.example .env
```

## Development

```bash
npm run dev
```

The app runs at `http://localhost:5173` and proxies API requests to `http://localhost:8000`.

## Build

```bash
npm run build
npm run preview
```

## Tests

```bash
npm test
npm run test:coverage
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API base URL | `http://localhost:8000/api/v1` |
| `VITE_APP_NAME` | Application name | `Phonebook` |
| `VITE_APP_VERSION` | Application version | `1.0.0` |

## Docker

The frontend is served by nginx in production. API requests to `/api/*` are proxied to the backend service.

```bash
docker compose up --build frontend
```
