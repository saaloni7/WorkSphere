# WorkSphere

Engineering productivity, performance, and project tracking platform.

This monorepo contains:

- **`backend/`** — FastAPI + PostgreSQL + SQLAlchemy async + Celery + JWT + GitHub integration. See [`backend/README.md`](backend/README.md).
- **`frontend/`** — React 18 + TypeScript + Redux Toolkit + Tailwind + Recharts. See [`frontend/README.md`](frontend/README.md).

## Quickstart

```bash
# Backend (port 8000)
cd backend
cp .env.example .env
docker compose up --build

# Frontend (port 5173)
cd ../frontend
cp .env.example .env
npm install
npm run dev
```

Open http://localhost:5173 — sign in with the seeded admin
`admin@worksphere.io` / `Admin@12345`.

## Highlights

- 8-table schema covering users, projects, tasks, commits, PRs, daily performance scores, performance trends, and project metric snapshots
- Daily performance scoring (productivity 40 % / completion 30 % / collaboration 30 %) computed nightly by Celery
- GitHub OAuth + REST sync of commits, pull requests, branches
- Real-time dashboard polling every 5 minutes with axios JWT refresh
- Production-ready Docker Compose stack (api + postgres + redis + celery worker + beat)
- Production-ready frontend Dockerfile with Nginx (gzip, asset caching, SPA fallback, `/api` reverse proxy)
