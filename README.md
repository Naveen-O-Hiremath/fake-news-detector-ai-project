# Fake News Detection Platform

An AI-powered fact-checking and misinformation detection platform, built as
a set of clean-architecture microservices: FastAPI backend, Next.js
dashboard, Celery-driven AI pipeline (OCR, claim extraction, RAG-based
evidence retrieval, multi-agent verification).

Built incrementally — see **[ROADMAP.md](ROADMAP.md)** for what's done vs.
planned, and **[ARCHITECTURE.md](ARCHITECTURE.md)** for how it's structured
and why.

## Status

**Phase 1 (scaffolding) and Phase 2 (auth & user management) are complete
and tested.** Article ingestion, the AI verification pipeline, and analytics
are scaffolded (folder structure, DB schema design, Celery task stubs) but
not yet implemented — see the roadmap.

## Stack

| Layer | Tech |
|---|---|
| Backend | FastAPI, Python 3.13, SQLAlchemy 2 (async), PostgreSQL, Redis, Celery, Pydantic v2 |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS v4, shadcn/ui, Recharts |
| AI (planned, deps in place) | pytesseract/pdf2image (OCR), langdetect, spaCy (NER), Qdrant (semantic search/RAG), LangGraph / Pydantic AI (multi-agent) |
| Infra | Docker Compose (dev), Kubernetes + kustomize (prod), GitHub Actions (CI/CD) |
| Auth | JWT (access + refresh), Argon2 password hashing, RBAC |

## Quickstart (Docker Compose)

```bash
cp .env.example .env        # fill in SECRET_KEY, POSTGRES_PASSWORD, etc.
docker compose up --build -d
docker compose exec backend alembic upgrade head
```

- API: http://localhost:8000/docs (Swagger) — health at `/api/v1/health/live`
- Frontend: http://localhost:3000
- Flower (Celery monitoring): http://localhost:5555

## Local development (without Docker)

**Backend**
```bash
cd backend
python -m venv .venv && .venv/Scripts/activate   # or source .venv/bin/activate on macOS/Linux
pip install -e ".[dev]"
cp ../.env.example .env     # point DATABASE_URL/REDIS_URL at localhost services
alembic upgrade head
uvicorn app.main:app --app-dir src --reload
```

**Frontend**
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## Testing

```bash
# Backend — unit + API integration tests (no external services required)
cd backend && pytest --cov=app --cov-report=term-missing   # gates at 90% coverage

# Backend — live-Postgres contract tests for the repository adapter
TEST_DATABASE_URL=postgresql+asyncpg://user:pass@localhost/db pytest tests/integration/test_repository_postgres.py

# Frontend — lint, typecheck, build
cd frontend && npm run lint && npm run build

# Frontend — Playwright e2e (builds + boots the app itself)
cd frontend && npm run test:e2e
```

See **[docs/testing-strategy](ARCHITECTURE.md#testing-strategy)** for why
tests are split into a fast tier (fakes) and a live-infra tier (real
Postgres).

## Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) — clean architecture layers, folder
  structure, observability, testing strategy, AI pipeline design
- [ROADMAP.md](ROADMAP.md) — phase-by-phase status
- [docs/db-schema.md](docs/db-schema.md) — implemented + planned tables
- [docs/api-spec.md](docs/api-spec.md) — endpoint reference (full OpenAPI at
  `/docs` once the backend is running)
- [infra/k8s/](infra/k8s/) — Kubernetes manifests (`base` + `dev`/`prod`
  overlays via kustomize)

## Repository layout

```
.
├── backend/          FastAPI service — see ARCHITECTURE.md for the layer breakdown
├── frontend/          Next.js dashboard
├── infra/k8s/          Kubernetes manifests (kustomize)
├── docs/                Schema, API spec, phase notes
├── .github/workflows/    CI/CD (backend-ci, frontend-ci, deploy)
├── docker-compose.yml    Local dev stack
└── Makefile               `make up`, `make test-backend`, `make migrate`, ...
```
