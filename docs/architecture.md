# Architecture

## Runtime shape

The service is a small FastAPI application backed by SQLAlchemy and PostgreSQL 16. `app.main` owns the ASGI application and mounts versioned routers for traditions, symbols, and oracle cards. Query services keep database access separate from route validation. Alembic owns schema evolution; SQLAlchemy models mirror the persisted contract.

```text
HTTP client
    |
FastAPI /api/v1 routes -- validation and visibility filters
    |
query services -- SQLAlchemy sessions
    |
PostgreSQL 16 -- knowledge tables, release checks, immutability triggers
```

The API is intentionally read-oriented in this phase. Editorial ingestion can use the same models and session boundary without making unreviewed rows public.

## Database and configuration

`docker-compose.yml` provides PostgreSQL 16 with a named volume and health check. The application reads `DATABASE_URL` from the environment or the repository-root `.env`; tests use `TEST_DATABASE_URL` and must not silently fall back to the application database. No credentials belong in source, documentation examples, or migrations.

## Migration chain

The current linear Alembic chain is:

1. `0001_baseline`
2. `0002_core_knowledge` — traditions, sources, symbols, and review/publication enums.
3. `0003_relationships` — interpretation dimensions, source links, and typed symbol relationships.
4. `0004_cards` — oracle card identities and card-symbol roles.
5. `0005_readings` — version-pinned Readings, draw snapshots, and PostgreSQL immutability triggers.

Use `uv run alembic upgrade head` from `backend/`. A migration is required only when changing structure, constraints, or enum values. Adding rows to the knowledge catalog is content work and uses the seed/editorial workflow described in [knowledge-schema](knowledge-schema.md).

## Knowledge releases and provenance

Every Reading records `knowledge_version`; phase 1 supports exactly `knowledge-v1`. A draw stores the card title, symbol label, and all user-facing text as snapshots, while retaining the source card foreign key. This means later editorial changes cannot rewrite what a completed Reading showed. Source associations and evidence-source links preserve why a claim exists; editorial prose is not silently promoted to historical evidence.

## Operational lifecycle

1. Migrate the database.
2. Load conservative, draft content using the idempotent seed or an approved editorial job.
3. Review historical evidence and modern interpretation independently.
4. Publish only records that pass the relevant review and provenance checks.
5. Generate Readings against `knowledge-v1`; once completed, their rows and draw snapshots are immutable.

For commands, see the repository [README](../README.md). For policy, see [data governance](data-governance.md).
