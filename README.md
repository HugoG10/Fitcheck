# FitCheck

Phase 2 is the marketing site and waitlist. Accounts, wardrobe, AI, and weather are not implemented.

## Requirements

- Node.js 22.13+ (or 24+) and npm
- Python 3.12+
- PostgreSQL 16+ for waitlist storage
- Linux, macOS, or WSL

## Local setup

Copy the environment examples. They contain local URLs and empty optional keys only.

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

Create a local database, apply `supabase/migrations/20261220120000_waitlist.sql` as the backend database role, and set `DATABASE_URL` in `backend/.env`. A hosted Supabase project can use the same migration. Waitlist writes stay on FastAPI.

If `DATABASE_URL` is empty, `GET /health` still works and `POST /api/v1/waitlist` returns `503`.

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install '.[dev]'
uvicorn app.main:create_app --factory --reload --port 8000
```

On Debian or Ubuntu, `python3 -m venv` needs the `python3-venv` package. If that package is unavailable:

```bash
python3 -m venv --without-pip .venv
python3 -m pip --python .venv install '.[dev]'
```

Confirm health:

```bash
curl -sS http://localhost:8000/health
```

Expected body: `{"status":"ok"}`. OpenAPI is at `http://localhost:8000/docs` and `/openapi.json`. The frontend clients follow that schema.

Join the waitlist:

```bash
curl -sS -X POST http://localhost:8000/api/v1/waitlist \
  -H 'Content-Type: application/json' \
  -d '{"email":"you@example.com","consent":true}'
```

### Frontend

In a second terminal:

```bash
cd frontend
npm ci --strict-peer-deps --engine-strict
npm run dev
```

Open `http://localhost:3000`. Use **Get early access** to submit the waitlist. The browser request is allowed only for origins listed in `CORS_ORIGINS`.

Leave `NEXT_PUBLIC_POSTHOG_KEY` blank to keep analytics off. When a key is set, the landing page sends `landing_visited` and `waitlist_registered` without emails, wardrobe data, or image URLs.

Production-style local run:

```bash
cd frontend
npm run build
npm start
```

## Checks

```bash
cd backend
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy app tests
.venv/bin/pytest
```

To include the live Postgres waitlist test:

```bash
FITCHECK_TEST_DATABASE_URL="$DATABASE_URL" .venv/bin/pytest tests/test_waitlist_db.py
```

```bash
cd frontend
npm run lint
npm run typecheck
npm run build
```

GitHub Actions runs frontend lint, typecheck, and build, plus backend lint, typecheck, and Pytest, on pull requests. The live database test is skipped in CI unless `FITCHECK_TEST_DATABASE_URL` is set.

## Environment

| File | Variables |
| --- | --- |
| `backend/.env.example` | `APP_ENV`, `CORS_ORIGINS`, `DATABASE_URL`, `WAITLIST_RATE_LIMIT_PER_IP_PER_HOUR` |
| `frontend/.env.example` | `NEXT_PUBLIC_APP_URL`, `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST` |

Do not put secrets in git. Do not put `DATABASE_URL` in frontend env files.

## Docs

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [ROADMAP.md](ROADMAP.md)
