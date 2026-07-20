# Database schema

PostgreSQL 16, accessed via SQLAlchemy 2 async ORM. Migrations live in
`backend/migrations/versions/` (Alembic); the mapping source of truth is
`backend/src/app/infrastructure/database/models/`.

This document describes the schema **as implemented (Phase 2)** plus the
**planned** tables for Phases 3-5, so the eventual shape is visible up front
even though only `users` exists today.

## Implemented (Phase 2)

### `users`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID | PK, `uuid4()` default |
| `email` | VARCHAR(320) | unique, indexed |
| `hashed_password` | VARCHAR(255) | Argon2 hash (passlib) — never plaintext |
| `full_name` | VARCHAR(255) | |
| `role` | ENUM `user_role` | `admin` \| `analyst` \| `editor` \| `viewer`, default `viewer` |
| `is_active` | BOOLEAN | default `true` — deactivated users fail auth |
| `is_verified` | BOOLEAN | default `false` — reserved for email verification (not yet enforced) |
| `created_at` | TIMESTAMPTZ | server default `now()` |
| `updated_at` | TIMESTAMPTZ | server default `now()`, updated on write |

RBAC is role-based today (four fixed roles checked via `require_roles(...)` in
`api/deps.py`). No separate `permissions` table yet — add one only if roles
need to become configurable rather than fixed.

## Planned (Phase 3 — article ingestion & preprocessing)

### `articles`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | PK |
| `submitted_by_id` | UUID | FK → `users.id` |
| `source_type` | ENUM `source_type` | `url` \| `image` \| `pdf` \| `text` |
| `source_url` | TEXT | nullable — set when `source_type = url` |
| `raw_text` | TEXT | extracted/OCR'd content |
| `language` | VARCHAR(8) | ISO 639-1, from language detection |
| `status` | ENUM `article_status` | `pending` \| `processing` \| `verified` \| `failed` |
| `created_at` / `updated_at` | TIMESTAMPTZ | |

### `article_assets`
Stores uploaded image/PDF blobs (or object-storage references) and OCR
metadata, one-to-many from `articles`.

## Planned (Phase 4 — claim extraction & evidence retrieval)

### `claims`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | PK |
| `article_id` | UUID | FK → `articles.id` |
| `text` | TEXT | extracted atomic claim |
| `entities` | JSONB | NER output (entity, type, span) |
| `embedding_id` | TEXT | Qdrant point ID for semantic search |

### `evidence_sources`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | PK |
| `claim_id` | UUID | FK → `claims.id` |
| `source_url` | TEXT | |
| `source_domain` | TEXT | indexed — joins to `source_credibility` |
| `snippet` | TEXT | retrieved passage |
| `relevance_score` | FLOAT | retrieval ranking score |

### `source_credibility`
| Column | Type | Notes |
|---|---|---|
| `domain` | TEXT | PK |
| `credibility_score` | FLOAT | 0-1, maintained by the credibility-scoring pipeline |
| `bias_rating` | ENUM | `left` \| `center-left` \| `center` \| `center-right` \| `right` \| `unknown` |
| `last_evaluated_at` | TIMESTAMPTZ | |

## Planned (Phase 5 — verification engine & reporting)

### `verification_reports`
| Column | Type | Notes |
|---|---|---|
| `id` | UUID | PK |
| `article_id` | UUID | FK → `articles.id` |
| `verdict` | ENUM `verdict` | `true` \| `mostly_true` \| `mixed` \| `mostly_false` \| `false` \| `unverifiable` |
| `confidence_score` | FLOAT | 0-1 |
| `explanation` | TEXT | LLM-generated, citation-linked rationale |
| `agent_trace` | JSONB | LangGraph/Pydantic-AI step-by-step trace for auditability |
| `created_at` | TIMESTAMPTZ | |

### `report_citations`
Join table linking a `verification_reports` row to the `evidence_sources`
rows it cites, so the UI can render inline citations.

## Conventions

- All PKs are UUIDv4 (`uuid.uuid4()` server/app-side default) — avoids
  sequential-ID enumeration and simplifies future sharding.
- All enums are native Postgres `ENUM` types (matches `domain/enums.py`
  `StrEnum` definitions one-to-one).
- `created_at`/`updated_at` on every table via `TimestampMixin`
  (`infrastructure/database/base.py`).
- Every migration is additive/reversible (`upgrade()`/`downgrade()` both
  implemented) — see `backend/migrations/versions/20260720_0001_create_users_table.py`
  for the pattern.
