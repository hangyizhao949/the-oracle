# THE ORACLE

**v0.1.0-alpha · early-stage portfolio project**

THE ORACLE is a quiet, culturally grounded reflection companion. It helps a person turn an everyday question into an editorially framed starting point, then shape that starting point into an original visual talisman. The project is intentionally a small, honest MVP: it offers perspectives for reflection, not deterministic fortune-telling.

> This repository is an early-stage portfolio release, not a production-ready application. Cultural records are draft/unreviewed, artwork is prototype material, and authentication, hosted persistence, and public operations are not complete.

## Product motivation

The project explores how historical knowledge can be presented with care in a contemporary creative tool. The backend keeps historical evidence, modern editorial interpretation, and original creative writing separate. The frontend makes that distinction tangible through a gentle journey from intention to guidance to a customizable portrait composition.

## What is included

- A React/Vite studio journey for entering an intention and receiving a deterministic cultural starting point.
- Six allowlisted I Ching starting recipes in the current private-preview flow, with stable hexagram identity and source notes.
- A guidance view that separates historical quotation, source attribution, contemporary interpretation, and personal inscription.
- Twelve curated composition presets, six intention themes, local draft persistence, undo/redo, and client-side 1800 × 2400 PNG export.
- A FastAPI + SQLAlchemy 2.0 backend with Alembic migrations, provenance-aware knowledge models, publication checks, and immutable Reading snapshots.
- A configurable OpenAI-compatible provider adapter. Mock mode remains the safe default and makes no network request.

## User workflow

1. Open the frontend and choose **Begin with an intention**.
2. Enter a non-sensitive sample intention, for example: “I want to move through a difficult transition with more clarity.”
3. Review the recommended cultural starting point and its historical/editorial boundaries.
4. Enter the artwork editor, choose a composition, adjust motifs or personal text, and download a PNG.

The demo keeps state in the current browser. It does not require sign-in and does not claim to save a private archive.

## Public frontend demo

The GitHub Pages build is a static, frontend-only demo at `https://hangyizhao949.github.io/the-oracle/`. It uses deterministic mock guidance only: it has no backend URL, database, API key, or external AI request.

## Screenshots

These screenshots are local mock-mode captures using the sample intention above. They contain no private user data and are illustrative of the alpha experience:

![Homepage](docs/screenshots/home.png)

![Guidance](docs/screenshots/guidance.png)

![Studio editor](docs/screenshots/studio.png)

## Architecture

```text
React + Vite frontend (GitHub Pages build is mock-only)
        │  optional local development API only
        ▼
FastAPI API ── services/providers ── PostgreSQL 16
        │
SQLAlchemy 2.0 ORM + Alembic migrations
        │
Provenance-aware cultural records and immutable Reading snapshots
```

The browser always validates an allowlisted recipe before displaying a recommendation. The server-side provider is optional for this alpha and is never configured with a key in frontend code. The mock provider is deterministic and is the recommended way to explore the project.

## Technology stack

- **Frontend:** React 19, TypeScript, Vite, React Router, TanStack Query, Vitest, Testing Library.
- **Backend:** Python 3.12+, FastAPI, SQLAlchemy 2.0, Pydantic, Alembic, Uvicorn.
- **Database:** PostgreSQL 16 (`postgres:16` in Docker Compose) for local development and Supabase-compatible PostgreSQL deployments.
- **Operations:** Docker Compose for local PostgreSQL; `uv` for the locked Python environment.

## Local installation

### 1. Prerequisites

- Node.js 20 or newer and npm.
- Python 3.12 or newer.
- [`uv`](https://docs.astral.sh/uv/).
- Docker Desktop (only required for PostgreSQL-backed API work).

### 2. Frontend-only mock preview

The frontend falls back to the deterministic catalog when `VITE_API_BASE_URL` is unset. This is the fastest and safest way to inspect the alpha:

```bash
cd frontend
npm ci
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

### 3. Full local API setup (optional)

Copy the safe placeholder file, then replace only the local database placeholders with values that stay on your machine:

```bash
cp .env.example .env
docker compose up -d postgres
cd backend
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

The seed entry point is conservative and idempotent; it keeps imported cultural records unpublished until review:

```bash
uv run python -c "from app.db.session import get_session; from app.seed import seed_knowledge; s=next(get_session()); seed_knowledge(s); s.commit(); s.close()"
```

Run the frontend in a second terminal. To use the local API, set `VITE_API_BASE_URL=http://localhost:8000` in a local, ignored frontend environment file. Never place an LLM key in a `VITE_*` variable; Vite variables are browser-visible.

## Mock mode and optional AI provider

Mock mode is the default:

```dotenv
READING_PROVIDER=mock
LLM_API_KEY=
```

The backend also supports an OpenAI-compatible provider through server-only environment variables. DeepSeek is supported by configuration, not by a provider-specific frontend integration:

```dotenv
READING_PROVIDER=openai_compatible
LLM_API_KEY=replace-with-a-server-side-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
LLM_TIMEOUT_SECONDS=30
LLM_MAX_TOKENS=1200
READING_PROMPT_VERSION=reading-prompt-v1
```

No live provider request is made by this release preparation. Keep `READING_PROVIDER=mock` for local demos and tests. Credentials belong only in the ignored repository-root `.env` or a deployment secret manager.

## Verification

From `frontend/`:

```bash
npm test -- --run
npm run build
```

From `backend/`:

```bash
uv run pytest
```

PostgreSQL-backed tests require a separate `TEST_DATABASE_URL`; they must never fall back to the development database.

## Current limitations

- The alpha is not production-ready and has no authentication, hosted archive, rate limiting, billing, or deployment configuration.
- The current browser preview uses demo/local state rather than user-owned Reading persistence.
- Most cultural cards remain draft/unreviewed and are not eligible for production Reading draws.
- Artwork provenance is documented, but generation/input rights and commercial clearance remain incomplete for some asset families; the artwork is prototype material rather than a rights-cleared commercial library.
- Some source records and translations explicitly remain pending independent verification.
- The visual editor is curated rather than a general-purpose design tool.

## Roadmap

1. Complete cultural review and publication governance for selected cards.
2. Add authentication and private Reading persistence.
3. Add a reviewed public Library with source-aware provenance views.
4. Introduce an authorized hosted AI provider with cost controls, observability, and privacy review.
5. Replace prototype artwork with cleared, card-specific visual assets.

## Cultural interpretation disclaimer

THE ORACLE presents historically situated materials alongside original modern editorial writing. A modern interpretation is not an ancient teaching, a source record is not automatically independent verification, and a generated Reading is not a prediction or professional advice. Historical quotations, translations, and review states must remain visible and appropriately limited. Please do not use the experience for medical, legal, financial, or other high-stakes decisions.

## Provenance and project documents

- [Architecture](docs/architecture.md)
- [Knowledge schema](docs/knowledge-schema.md)
- [API specification](docs/api-specification.md)
- [Data governance](docs/data-governance.md)
- [Cultural research dossiers](docs/)
- [Artwork provenance notes](frontend/public/assets/README.md)
- [License and provenance notices](LICENSE-NOTICES.md)

### Enable GitHub Pages (maintainer step)

After reviewing the release snapshot, push `main` and select **Settings → Pages → Source: GitHub Actions** in the repository. The workflow at `.github/workflows/deploy-pages.yml` builds `frontend/`, runs its tests, creates the `/the-oracle/` subpath bundle and SPA `404.html`, then deploys the static artifact. No repository or environment secrets are required.

## License

No open-source license is granted yet. All rights remain with the project owner and the respective artwork/source rights holders unless a file states otherwise.
