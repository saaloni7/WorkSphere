# WorkSphere — FastAPI Backend

Production-ready backend for WorkSphere: a work-tracking platform that combines task
management, GitHub activity ingestion, daily-computed performance scores, and a
dashboard service for engineering teams.

Stack: **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0 async**, **Alembic**, **JWT**,
**Celery + Redis**, **GitHub REST API**, **Docker Compose**.

---

## Architecture

```
app/
├── api/
│   ├── deps.py                 # Auth/role dependencies
│   └── routes/
│       ├── auth.py             # Register / login / GitHub OAuth / refresh / me
│       ├── users.py            # User CRUD + per-user perf/commits/trend
│       ├── projects.py         # Project CRUD + metrics
│       ├── tasks.py            # Task CRUD + status / overdue / by-deadline
│       ├── github.py           # Sync, commits, PRs, branches, activity
│       └── dashboard.py        # Aggregated dashboard + team perf
├── config/                     # Settings + async DB engine
├── exceptions/                 # AppException hierarchy → standardized JSON errors
├── middleware/                 # Request logger + global error handlers
├── models/                     # 8 SQLAlchemy ORM tables
├── repositories/               # Async CRUD per entity (no SQL outside this layer)
├── schemas/                    # Pydantic v2 request/response models
├── services/                   # Business logic (no SQL in routes)
├── tasks/celery_app.py         # Celery app + nightly score / hourly sync / daily metrics
└── utils/                      # security (JWT, bcrypt), encryption (Fernet), helpers
alembic/                        # Migrations including seed data
```

Layers strictly downward: **routes → services → repositories → models**. Schemas are
the only Pydantic representations crossing layer boundaries.

---

## Quickstart with Docker

```bash
cp .env.example .env
# (Optional) Generate a strong Fernet key for github_token encryption
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Paste the value into ENCRYPTION_KEY in .env

docker-compose up --build
```

Services started:

| Container               | Port  | Purpose                              |
|-------------------------|-------|--------------------------------------|
| worksphere-api          | 8000  | FastAPI (auto runs `alembic upgrade head`) |
| worksphere-postgres     | 5432  | PostgreSQL 16                        |
| worksphere-redis        | 6379  | Redis (broker + result backend)      |
| worksphere-celery-worker| —     | Celery worker (3 scheduled tasks)    |
| worksphere-celery-beat  | —     | Celery beat scheduler                |

Open `http://localhost:8000/docs` for the interactive Swagger UI.

Default seeded users (change in production):

| Email                    | Password       | Role      |
|--------------------------|----------------|-----------|
| admin@worksphere.io      | Admin@12345    | ADMIN     |
| manager@worksphere.io    | Manager@123    | MANAGER   |
| dev@worksphere.io        | Developer@123  | DEVELOPER |
| design@worksphere.io     | Designer@123   | DESIGNER  |

---

## Local development (without Docker)

```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start postgres + redis (or run via docker-compose up postgres redis)
cp .env.example .env

alembic upgrade head
uvicorn app.main:app --reload

# In separate terminals
celery -A app.tasks.celery_app worker --loglevel=info
celery -A app.tasks.celery_app beat   --loglevel=info
```

---

## Environment variables

| Variable                          | Required | Notes                                                     |
|-----------------------------------|----------|-----------------------------------------------------------|
| `DATABASE_URL`                    | yes      | asyncpg DSN, e.g. `postgresql+asyncpg://...`              |
| `DATABASE_URL_SYNC`               | yes      | psycopg2 DSN used by Alembic                              |
| `JWT_SECRET`                      | yes      | Long random string                                        |
| `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | no       | Default 15                                                |
| `JWT_REFRESH_TOKEN_EXPIRE_DAYS`   | no       | Default 7                                                 |
| `ENCRYPTION_KEY`                  | yes (prod) | Fernet key (44 chars). If omitted, derived from JWT secret (dev only). |
| `REDIS_URL` / `CELERY_BROKER_URL` | yes      | Redis URLs                                                |
| `GITHUB_CLIENT_ID` / `GITHUB_CLIENT_SECRET` | yes (for OAuth) | OAuth app credentials                       |
| `GITHUB_REDIRECT_URI`             | yes (for OAuth) | Must match the OAuth app config                    |
| `CORS_ORIGINS`                    | no       | JSON array or comma-separated list                        |
| `RATE_LIMIT_PER_MINUTE`           | no       | Per-IP, applied via slowapi (default 120)                 |

---

## Performance scoring

Computed per `(user, project, day)` and persisted in `performance_scores`. A trend row is also written into `performance_trends` so the API can compute IMPROVING / DECLINING / STABLE trajectories cheaply.

**Productivity (40 %)** — last 30-day commit / PR / line totals normalised against the team mean:

```
productivity = (
    user_commits / avg_team_commits * 0.40 +
    user_lines   / avg_team_lines   * 0.35 +
    user_prs     / avg_team_prs     * 0.25
) * 100        # capped 0–100
```

**Task completion (30 %)** — `((completion_rate * 0.4) + (on_time_rate * 0.4) + (quality_factor * 0.2)) * 100`. `quality_factor = 1 - rework_count / tasks_completed`.

**Collaboration (30 %)** — `((reviews_ratio * 0.5) + (comments_ratio * 0.3) + (help_factor * 0.2)) * 100`.

**Overall** — `productivity * 0.4 + completion * 0.3 + collaboration * 0.3`, mapped to:

| Range   | Status            |
|---------|-------------------|
| 90–100  | High Performer    |
| 80–89   | Good              |
| 70–79   | Average           |
| 60–69   | Below Average     |
| 1–59    | Poor              |
| 0       | Idle              |

**Project progress** (snapshot in `project_metrics`):

```
planned_progress = (today - start_date) / (end_date - start_date) * 100
actual_progress  = (completed_tasks / total_tasks) * 100
days_remaining   = max(0, end_date - today)
```

State labels: **On Track** if `actual >= planned - 5`, **At Risk** if `actual >= planned - 15`, **Behind** otherwise.

---

## API reference (selected)

| Method | Path                                | Auth          | Notes                                         |
|--------|-------------------------------------|---------------|-----------------------------------------------|
| POST   | `/api/auth/register`                | public        | Register + return tokens                      |
| POST   | `/api/auth/login`                   | public        | Email/password → access + refresh             |
| POST   | `/api/auth/github`                  | public        | Exchange OAuth code, persist encrypted token  |
| POST   | `/api/auth/refresh`                 | public        | Rotate access/refresh                         |
| GET    | `/api/auth/me`                      | Bearer        | Current user                                  |
| GET    | `/api/users`                        | Admin         | List + filters (role, is_active)              |
| POST   | `/api/projects`                     | Admin/Manager | Create project                                |
| GET    | `/api/projects/{id}/metrics`        | Bearer        | Daily snapshot (auto-computed if missing)     |
| GET    | `/api/tasks?project_id=&status=`    | Bearer        | Filter / paginate                             |
| PUT    | `/api/tasks/{id}/status`            | Bearer        | Sets `completed_date` automatically           |
| GET    | `/api/tasks/overdue`                | Bearer        | `due_date < today AND status != DONE`         |
| POST   | `/api/github/sync?project_id=`      | Admin/Manager | Pull commits + PRs into DB                    |
| GET    | `/api/github/activity?project_id=&timeframe=week` | Bearer | Aggregated stats               |
| GET    | `/api/dashboard?project_id=`        | Bearer        | Full dashboard payload                        |
| GET    | `/api/team-performance?project_id=` | Bearer        | Per-user latest scores                        |
| GET    | `/api/team-performance/weekly`      | Bearer        | Week-over-week comparison                     |
| GET    | `/api/users/{id}/performance`       | Bearer        | Latest score in a project                     |
| GET    | `/api/users/{id}/performance-trend` | Bearer        | Trend records (default 90 days)               |

Errors are returned as

```json
{ "error": "Resource not found", "status_code": 404 }
```

---

## GitHub integration

1. Create a GitHub OAuth App with redirect `http://localhost:8000/api/auth/github/callback` (or your prod URL).
2. Set `GITHUB_CLIENT_ID` and `GITHUB_CLIENT_SECRET` in `.env`.
3. The frontend redirects users to GitHub's OAuth screen. After approval, GitHub redirects back with `?code=`.
4. The frontend POSTs that `code` to `POST /api/auth/github` — the backend exchanges it for an access token, encrypts it with Fernet, persists it in `users.github_token`, and returns first-party JWT tokens.
5. `POST /api/github/sync?project_id=...` ingests commits + PRs for the project's `repository_url`.

The hourly Celery task `sync_github_commits` does the same automatically using each project's manager token.

---

## Background jobs (Celery beat)

| Task                                | Schedule       | Effect                                          |
|-------------------------------------|----------------|-------------------------------------------------|
| `calculate_all_performance_scores`  | Daily 02:00 UTC| Recomputes `performance_scores` + trends        |
| `sync_github_commits`               | Hourly         | Sync all projects' commits / PRs                |
| `snapshot_project_metrics`          | Daily 01:00 UTC| Writes a `project_metrics` row per project      |

---

## Migrations

```bash
# Generate a new migration after editing models
alembic revision --autogenerate -m "describe change"

# Apply migrations
alembic upgrade head

# Rollback the most recent
alembic downgrade -1
```

The initial migration (`001_initial`) creates every table, every index, every foreign-key with `ON DELETE CASCADE` (or `SET NULL` for nullable FKs), and seeds an admin + manager + developer + designer + sample project + sample tasks.

---

## Troubleshooting

- **`alembic upgrade head` errors before postgres is ready** — `docker-compose` already waits via healthchecks; locally, run `pg_isready` before the first migration.
- **GitHub sync returns 0 commits** — confirm the project's `repository_url` is parseable (`https://github.com/<owner>/<repo>`) and the user issuing sync has stored a GitHub token.
- **`InvalidToken` decrypting GitHub tokens after rotating `ENCRYPTION_KEY`** — re-link GitHub to overwrite the encrypted column. Tokens encrypted with the old key cannot be recovered.
- **JWT 401 right after login** — clock skew between client and server > 60s; sync clocks or extend `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`.
- **Empty dashboard** — make sure Celery beat has run at least once, or hit `POST /api/github/sync` and `GET /api/projects/{id}/metrics` (the latter forces a snapshot).
