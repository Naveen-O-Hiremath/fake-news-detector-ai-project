# Roadmap

Status of the incremental build plan. Each phase is meant to land as a
working, tested increment — not a stub.

## Phase 1 — Project scaffolding ✅ done

- Monorepo layout (`backend/`, `frontend/`, `infra/`, `docs/`, `.github/`)
- Backend: FastAPI + Python 3.13 + SQLAlchemy 2 (async) + Alembic, clean
  architecture folder structure, structured logging, health checks (`/live`,
  `/ready`), Prometheus metrics, centralized Pydantic-settings config
- Frontend: Next.js 16 + React 19 + TypeScript + Tailwind v4 + shadcn/ui,
  dark mode, Recharts wired to a validated color palette
- Docker Compose (Postgres, Redis, Qdrant, backend, celery worker/beat,
  flower, frontend) for local dev
- Kubernetes manifests (kustomize `base` + `dev`/`prod` overlays) for
  production deployment, validated with `kubectl kustomize`
- CI/CD: GitHub Actions for backend (lint/mypy/pytest+coverage gate/docker
  build), frontend (lint/build/Playwright e2e), and a build-and-deploy
  pipeline

## Phase 2 — Authentication and user management ✅ done

- JWT access/refresh tokens (HS256, python-jose), Argon2 password hashing
- Register / login / refresh / `me` endpoints
- Role-based access control (`admin`/`analyst`/`editor`/`viewer`) via a
  `require_roles(...)` FastAPI dependency
- Admin-only user management endpoints (list/get/delete) + a working admin
  users page in the frontend
- `users` table + Alembic migration
- 39 backend tests (unit + API integration via fakes + live-Postgres
  contract tests), 96% coverage; 10 Playwright e2e tests for the auth UI

## Phase 3 — Article ingestion and preprocessing 🔜 next

- `articles` / `article_assets` tables + migration
- `POST /articles` (URL, text, image, PDF upload)
- OCR pipeline (pytesseract + pdf2image) as a Celery task
- Language detection (langdetect)
- Article status state machine (`pending` → `processing` → `verified`/`failed`)
- Frontend: article submission form, article list/detail views (replacing
  the current "Coming soon" placeholder)

## Phase 4 — AI claim extraction and evidence retrieval

- NER + claim extraction (spaCy) as a Celery task, writing to `claims`
- Embedding generation + indexing into Qdrant (`indexing_tasks.py`)
- Evidence retrieval from trusted sources (semantic search over Qdrant +
  source allowlist), writing to `evidence_sources`
- Source credibility scoring (`source_credibility` table)
- Bias detection pass

## Phase 5 — Verification engine and reporting

- Multi-agent workflow (LangGraph and/or Pydantic AI — both already declared
  as dependencies) orchestrating: claim extraction → evidence retrieval →
  credibility scoring → bias detection → verdict synthesis
- `verification_reports` + `report_citations` tables
- `POST /articles/{id}/verify` (async, Celery-backed) and
  `GET /articles/{id}/report`
- Explainable AI: citation-linked rationale, confidence scoring
- Image authenticity checks
- Frontend: verification report view with citations (replacing the current
  "Coming soon" placeholder)

## Phase 6 — Dashboard and analytics

- `/analytics/*` endpoints backing the dashboard charts (currently rendering
  placeholder data — see `components/dashboard/*.tsx`)
- Verification volume, verdict distribution, source credibility trends
- Org-wide activity feed

## Phase 7 — Performance optimization, security hardening, production deployment

- Load testing + query/index tuning
- Rate limiting, security headers, dependency audit, secret rotation
- OpenTelemetry tracing wired end-to-end (dependencies already in place)
- Production runbooks, SLOs, alerting

## Explicit simplifications to revisit

- **Route guarding is client-side** (checked on mount, tokens in
  `localStorage`) — see `ARCHITECTURE.md`. Move to httpOnly session cookies
  + `proxy.ts` if SSR-protected routes become necessary.
- **Dashboard charts use placeholder data** until Phase 6 ships the
  analytics API.
- **Email verification is modeled but not enforced** (`is_verified` exists
  on `users` but no verification email flow yet).
