# WorkSphere Frontend

Production-grade React 18 + TypeScript dashboard for the WorkSphere backend.

Stack: **Vite 5**, **React 18**, **TypeScript 5**, **Redux Toolkit**, **Tailwind CSS** with a custom dark theme, **Recharts**, **React Router v6**, **Axios** with JWT auto-refresh.

## Quickstart

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

Then open http://localhost:5173. The Vite dev server proxies `/api/*` to the backend at `http://localhost:8000` (configurable via `VITE_API_PROXY_TARGET`). The seeded admin works out of the box: `admin@worksphere.io` / `Admin@12345`.

## Environment variables

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | Base path for backend calls (default `/api`) |
| `VITE_API_PROXY_TARGET` | Backend URL the dev proxy points at (default `http://localhost:8000`) |
| `VITE_POLLING_INTERVAL` | Dashboard refresh cadence in ms (default 300000) |
| `VITE_GITHUB_CLIENT_ID` | GitHub OAuth app client ID (optional) |
| `VITE_GITHUB_REDIRECT_URI` | OAuth callback (default `http://localhost:5173/auth/github/callback`) |

## Scripts

```bash
npm run dev         # vite dev server
npm run build       # tsc + vite build → ./dist
npm run preview     # serve the production build locally
npm run type-check  # tsc --noEmit
npm run lint        # eslint .
npm run format      # prettier
```

## Project layout

```
src/
├── App.tsx                # Routes + protected route wrapper
├── main.tsx               # React/Redux/Router providers
├── components/
│   ├── charts/            # Recharts wrappers (Line, Bar, Donut, Tooltip)
│   ├── common/            # Button, Card, Badge, Avatar, Modal, Spinner, ErrorBoundary, Toast
│   ├── dashboard/         # MetricCard + 6 widgets (team, task overview, git, progress, status, deadline)
│   └── layout/            # Header, Sidebar, Footer, DashboardLayout
├── hooks/                 # useAuth, useApi, useFetch, useMetrics
├── pages/                 # Dashboard, TaskBoard, TeamPerformance, ProjectProgress, GitActivity, Analytics, Login, GitHubCallback, NotFound
├── services/              # axios client + auth/users/projects/tasks/dashboard
├── store/                 # configureStore + 6 slices (auth, project, task, performance, metrics, ui)
├── styles/                # globals.css, animations.css, theme.ts (color tokens)
├── types/                 # auth, project, task, performance, api
└── utils/                 # constants, formatters, validators, helpers (cn)
```

## Design system

Color tokens are defined in `tailwind.config.js` under `ws-dark-*`, `ws-primary-*`, `ws-success-*`, `ws-warning-*`, `ws-danger-*`, `ws-info-*`, `ws-purple`, `ws-orange`. Compose UI through the `card`, `btn`, `btn-primary`, `badge-*`, `data-table` component classes defined in `src/styles/globals.css`. Animation utilities (`ws-fade-in`, `ws-slide-up`, `spin`, `pulse-soft`) live in `src/styles/animations.css`.

## Real-time updates

`useMetrics` (in `src/hooks/useMetrics.ts`) dispatches `fetchDashboardThunk` and `fetchTeamPerformanceThunk` immediately, then on every `VITE_POLLING_INTERVAL` tick (default 5 minutes). It returns the slice state plus `lastUpdated` so widgets can render relative timestamps.

## JWT handling

`src/services/api.ts` adds the access token to every request, queues requests during refresh, and on 401 calls `/api/auth/refresh` exactly once. If the refresh fails, the user is sent to `/login`.

## GitHub OAuth flow

1. Click "Continue with GitHub" on `/login` (requires `VITE_GITHUB_CLIENT_ID`).
2. GitHub redirects to `/auth/github/callback?code=…`.
3. `GitHubCallbackPage` posts the code to `/api/auth/github`, receives JWTs, hydrates auth state, and lands the user on `/`.

## Production build

```bash
npm run build
docker build -t worksphere-frontend .
docker run -p 8080:80 worksphere-frontend
```

The bundled Nginx config serves the SPA, gzip-encodes assets, caches `/assets/*` for one year, and proxies `/api/*` to a backend service named `api` (matching the backend Docker Compose service).
