# FitCheck

Phase 6 adds account export, tighter security checks, automated tests, and host configuration for Vercel and Railway. The hosted Supabase project is separate from this repository. Vercel and Railway are not created by these files.

## Requirements

- Node.js 22.13+ (or 24+) and npm
- Python 3.12+
- PostgreSQL 16+ for waitlist-only local storage, or the Supabase CLI for Phase 3 Auth
- Docker, when using the local Supabase stack
- Linux, macOS, or WSL

## Local setup

Copy the environment examples. They contain local URLs and empty optional keys only.

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

### Local Supabase

Phase 3 Auth, remaining tables, and the private `wardrobe` bucket need a Supabase project. Local development can use the CLI:

```bash
supabase start
supabase status -o env
```

Put the local API URL, anon key, service role key, JWT secret, and database URL into the ignored env files. Never commit those values. Never put `SUPABASE_SERVICE_ROLE_KEY` in a frontend env file.

`supabase start` applies `supabase/migrations/`. The Auth site URL is `http://localhost:3000`. Confirmation and password-reset mail is captured at `http://127.0.0.1:54324`.

A hosted development project can use the same migrations. Enable email confirmations there as well.

**Production Auth email needs a configured SMTP provider before FitCheck sends verification or password-reset mail to external users.** Built-in Supabase Auth mail is for local and team testing only.

If Supabase values are empty, marketing pages and `GET /health` still work. Sign-in screens say Auth is not configured, and authenticated API routes return `503`.

Waitlist-only setups can still use a local Postgres database and `supabase/migrations/20261220120000_waitlist.sql`. Profile routes need the Phase 3 migration on Supabase Postgres.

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

Authenticated profile, wardrobe, outfit, weather, and export routes expect `Authorization: Bearer <access_token>`. FastAPI verifies the Supabase JWT and loads the user id from the token. Wardrobe and stylist routes also require a verified email. `GET /api/v1/account/export` returns the signed-in user's profile, wardrobe metadata, outfits, and usage records.

Set `OPENAI_API_KEY` in `backend/.env` to classify clothing and propose outfits. If the key is empty, uploads and manual edits still work, `POST /api/v1/wardrobe/classify` returns `503`, and outfit generation uses the wardrobe rules. The default model is `gpt-6-luna`. Weather uses Open-Meteo and a city saved on the profile. The free Open-Meteo APIs cover a non-commercial beta. Show the in-app credit next to the forecast.

### Frontend

In a second terminal:

```bash
cd frontend
npm ci --strict-peer-deps --engine-strict
npm run dev
```

Open `http://localhost:3000`. Create an account at `/register`, confirm the email from the local inbox, then finish onboarding. `/onboarding` and `/app` redirect to `/login` when there is no server-side session. After verification, add clothing photos from `/app/wardrobe`.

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

GitHub Actions runs frontend lint, typecheck, and build, plus backend lint, typecheck, Pytest, and an API image build, on pull requests. The live database test is skipped in CI unless `FITCHECK_TEST_DATABASE_URL` is set.

Hosted beta steps are in [DEPLOY.md](DEPLOY.md).

## Environment

| File | Variables |
| --- | --- |
| `backend/.env.example` | `APP_ENV`, `CORS_ORIGINS`, `DATABASE_URL`, `WAITLIST_RATE_LIMIT_PER_IP_PER_HOUR`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_JWT_SECRET`, `OPENAI_API_KEY`, `OPENAI_MODEL`, `CLASSIFY_RATE_LIMIT_PER_USER_PER_DAY`, `GENERATE_RATE_LIMIT_PER_USER_PER_DAY` |
| `frontend/.env.example` | `NEXT_PUBLIC_APP_URL`, `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_POSTHOG_KEY`, `NEXT_PUBLIC_POSTHOG_HOST`, `NEXT_PUBLIC_SUPABASE_URL`, `NEXT_PUBLIC_SUPABASE_ANON_KEY` |

Do not put secrets in git. Do not put `DATABASE_URL` or `SUPABASE_SERVICE_ROLE_KEY` in frontend env files.

## Docs

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [ROADMAP.md](ROADMAP.md)
- [DEPLOY.md](DEPLOY.md)
