# FitCheck

Phase 1 is the local foundation only: a Next.js placeholder page, a FastAPI `GET /health` service, and the approved architecture documents. Wardrobe, auth, waitlist, AI, and analytics are not implemented.

## Requirements

- Node.js 22.13+ (or 24+) and npm
- Python 3.12+
- Linux, macOS, or WSL

## Local setup

Copy the environment examples. They contain local URLs only.

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install '.[dev]'
uvicorn app.main:create_app --factory --reload --port 8000
```

On Debian or Ubuntu, `python3 -m venv` needs the `python3-venv` package. If that package is unavailable, create the environment without pip and install into it from the host interpreter:

```bash
python3 -m venv --without-pip .venv
python3 -m pip --python .venv install '.[dev]'
```

Confirm health:

```bash
curl -sS http://localhost:8000/health
```

Expected body: `{"status":"ok"}`. OpenAPI is at `http://localhost:8000/docs` and `/openapi.json`. The frontend health client follows that schema.

### Frontend

In a second terminal:

```bash
cd frontend
npm ci --strict-peer-deps --engine-strict
npm run dev
```

Open `http://localhost:3000` and use **Check API health**. The browser request is allowed only for origins listed in `CORS_ORIGINS`.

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

```bash
cd frontend
npm run lint
npm run typecheck
npm run build
```

GitHub Actions runs these frontend and backend checks on pull requests.

## Environment

| File | Variables |
| --- | --- |
| `backend/.env.example` | `APP_ENV`, `CORS_ORIGINS` |
| `frontend/.env.example` | `NEXT_PUBLIC_APP_URL`, `NEXT_PUBLIC_API_URL` |

Do not put secrets in git. Later phases add Supabase, OpenAI, weather, and analytics variables when those services are actually wired.

## Docs

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [ROADMAP.md](ROADMAP.md)
