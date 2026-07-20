# Architecture

## Principles

The backend follows **Clean Architecture / DDD**, with dependencies pointing
inward: `api` → `application` → `domain`, and `infrastructure` implementing
interfaces the inner layers define. Nothing in `domain/` or `application/`
imports FastAPI, SQLAlchemy, or any framework — that's what makes the use
cases testable with in-memory fakes (see `backend/tests/fakes.py`) and the
persistence layer swappable without touching business logic.

```
┌─────────────────────────────────────────────────┐
│  api/            FastAPI routes, Pydantic schemas,│
│                   DI wiring, RBAC guards           │
├─────────────────────────────────────────────────┤
│  application/    Use cases (orchestration), DTOs   │
├─────────────────────────────────────────────────┤
│  domain/         Entities, enums, repository       │
│                   interfaces (ports) — zero deps    │
├─────────────────────────────────────────────────┤
│  infrastructure/ SQLAlchemy repos (adapters), Redis,│
│                   Celery, JWT, cache — implements    │
│                   domain ports                       │
└─────────────────────────────────────────────────┘
```

**Repository pattern**: `domain/repositories/user_repository.py` defines the
`UserRepository` abstract interface; `infrastructure/repositories/sqlalchemy_user_repository.py`
implements it. Use cases depend on the interface via constructor injection,
resolved per-request by `api/deps.py`.

**Service/use-case pattern**: each business operation is a single-purpose
class in `application/use_cases/` (`RegisterUserUseCase`,
`AuthenticateUserUseCase`, `RefreshTokenUseCase`, ...) with one public
`execute()` method. API endpoints are thin — they parse/validate the request,
call a use case, and map the result to a response schema.

## Backend folder structure

```
backend/
├── src/app/
│   ├── main.py                  composition root — FastAPI app factory
│   ├── core/                    config, logging, security primitives, exceptions
│   ├── domain/
│   │   ├── entities/            plain dataclasses (User, ...)
│   │   ├── enums.py             UserRole, ArticleStatus, Verdict, SourceType
│   │   └── repositories/        abstract interfaces (ports)
│   ├── application/
│   │   ├── use_cases/           one class per business operation
│   │   ├── dto/                 use-case input/output types
│   │   └── interfaces/          cross-cutting application-level ports
│   ├── infrastructure/
│   │   ├── database/            SQLAlchemy engine, session, ORM models
│   │   ├── repositories/        concrete repository implementations
│   │   ├── cache/                Redis client
│   │   ├── security/             JWT issuance/verification
│   │   └── messaging/            Celery app
│   ├── api/
│   │   ├── v1/endpoints/        route handlers, one module per resource
│   │   ├── v1/router.py         aggregates all v1 routers
│   │   ├── deps.py               DI + auth/RBAC dependencies
│   │   ├── schemas.py            Pydantic v2 request/response models
│   │   └── middleware/          request-context logging, etc.
│   └── workers/                  Celery task modules (ingestion, indexing, verification)
├── migrations/                   Alembic — one file per schema change
└── tests/
    ├── unit/                     use cases + infra units, no I/O
    ├── integration/              API tests via httpx against the real FastAPI app
    │                             (repository swapped for an in-memory fake)
    └── fakes.py                  in-memory repository implementations
```

## Frontend structure

Next.js 16 App Router, React 19, TypeScript, Tailwind v4, shadcn/ui (Base UI
primitives under the `base-nova` preset).

```
frontend/
├── app/
│   ├── (auth)/login, (auth)/register    unauthenticated routes
│   └── (dashboard)/dashboard/...         authenticated routes (client-guarded)
├── components/
│   ├── ui/          shadcn primitives (button, card, table, ...)
│   ├── layout/       sidebar, header, theme toggle
│   ├── dashboard/     stat cards, charts
│   └── providers/     theme provider
├── lib/               API client (axios + refresh interceptor), auth store
│                       (zustand + persist), zod validation schemas
└── tests/              Playwright e2e specs
```

Auth tokens are held in a zustand store persisted to `localStorage`; the
axios client attaches the access token and transparently refreshes on a 401.
Route protection is currently **client-side** (checked in
`app/(dashboard)/layout.tsx` on mount) because tokens live in
`localStorage`, which a server component or `proxy.ts` can't read. Moving to
httpOnly session cookies would enable SSR-level route guarding — worth
revisiting once the app needs it.

## Observability

- **Structured logging**: `structlog`, JSON in prod/staging, console-pretty in
  dev (`core/logging.py`). Every request gets a `request_id` bound to log
  context by `RequestContextMiddleware` and echoed back as `X-Request-ID`.
- **Health checks**: `/health/live` (process up) vs `/health/ready`
  (dependencies reachable) — the split matters for k8s: liveness failures
  restart the pod, readiness failures just pull it from the load balancer.
- **Metrics**: Prometheus metrics exposed at `/metrics` via
  `prometheus-fastapi-instrumentator`.
- **Tracing**: OpenTelemetry dependencies are wired into `pyproject.toml`;
  exporter configuration (`OTEL_EXPORTER_OTLP_ENDPOINT`) is a settings field
  ready for Phase 7 (production hardening).

## Testing strategy

Two tiers, deliberately separated:

1. **Fast tier** (`tests/unit/`, `tests/integration/`) — runs with no
   external services. API integration tests hit the real FastAPI app via
   `httpx.AsyncClient` but substitute `FakeUserRepository` for the database,
   so they exercise real routing, validation, RBAC, and error handling.
   This tier gates on `fail_under = 90` coverage (see `pyproject.toml`).
2. **Live-infra tier** (`tests/integration/test_repository_postgres.py`) —
   contract-tests the SQLAlchemy repository against a real Postgres. Skipped
   locally unless `TEST_DATABASE_URL` is set; runs in CI against a
   `postgres:16-alpine` service container (`.github/workflows/backend-ci.yml`).

This mirrors the repository pattern itself: the fast tier proves the
business logic is correct against the *interface*; the live tier proves the
*adapter* honors that interface against the real database.

Frontend testing uses Playwright (`frontend/tests/`) against a production
build (`playwright.config.ts` boots `next build && next start`), covering
form validation, route guarding, and the theme toggle. Full login/register
happy-path e2e coverage against a live backend is a natural next addition
once CI wires up a backend service alongside the frontend job.

## Background jobs

Celery, backed by Redis (`infrastructure/messaging/celery_app.py`). Task
modules are stubbed by domain area (`workers/ingestion_tasks.py`,
`indexing_tasks.py`, `verification_tasks.py`) so Phases 3-5 add task bodies
without restructuring the worker layer. `celery-worker` and `celery-beat`
run as separate containers/deployments from the API.

## AI pipeline (Phases 4-5, architecture reserved now)

- **OCR**: `pytesseract` + `pdf2image` for images/PDFs (deps already in
  `pyproject.toml`).
- **Language detection**: `langdetect`.
- **NER / claim extraction**: `spacy`.
- **Semantic search / RAG**: `qdrant-client` against a Qdrant collection
  (`QDRANT_COLLECTION`), embeddings via the configured `EMBEDDING_MODEL`.
- **Multi-agent orchestration**: `langgraph` and/or `pydantic-ai` (both
  declared as dependencies) drive the verification workflow — claim
  extraction → evidence retrieval → credibility scoring → bias detection →
  verdict synthesis with citations.
- Each stage is designed to be a Celery task writing into `claims`,
  `evidence_sources`, and `verification_reports` (see `docs/db-schema.md`),
  so the pipeline is resumable and auditable rather than one monolithic call.
