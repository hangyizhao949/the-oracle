# API specification (phase 1)

The FastAPI application exposes read-only knowledge queries under `/api/v1`. The interactive OpenAPI document is available at `/docs` when running Uvicorn. These routes require no authentication in the current phase. Responses use the `published` publication filter by default; `status` and `publication_status` are optional, equivalent filters, and pagination/query values are validated by Pydantic schemas.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/v1/traditions` | Return a paginated `Page[TraditionSummary]` (`id`, `code`, `name`, `description`, `parent_tradition_id`). Visibility is derived from a tradition having a symbol at the requested publication status. |
| `GET` | `/api/v1/traditions/{identifier}` | Return `TraditionDetail` plus `child_traditions` summaries whose child traditions have visible symbols. The identifier accepts a tradition UUID or code. |
| `GET` | `/api/v1/symbols` | Return a paginated `Page[SymbolSummary]` (`id`, `slug`, `canonical_name`, `category`, and tradition summary), with tradition, category, historical-name, review, and publication filters. |
| `GET` | `/api/v1/symbols/{identifier}` | Return `SymbolDetail`: separated `historical_evidence`, `modern_interpretation`, `cultural_safety`, plus visible `sources` and typed `relationships`. The identifier accepts a symbol UUID or slug. |
| `GET` | `/api/v1/symbols/{identifier}/sources` | Return source fields including citation metadata, `claim_supported`, `language_code`, `original_title`, `translator_or_editor`, evidence/publication statuses, and notes. The response does not include the association's `relationship_type`. |
| `GET` | `/api/v1/symbols/{identifier}/relationships` | Return incoming and outgoing typed relationships with classification, description, target symbol UUID/slug/name, and an optional evidence source. |
| `GET` | `/api/v1/oracle-cards` | Return a paginated `Page[OracleCardSummary]` (`id`, `slug`, `name`, subtitle, artwork brief, description, publication status). |
| `GET` | `/api/v1/oracle-cards/{identifier}` | Return `OracleCardDetail` plus ordered `symbols` associations (`symbol_id`, slug, canonical name, role, display order). The identifier accepts a card UUID or slug. |

UUIDs are accepted alongside stable codes/slugs: tradition `code`, symbol `slug`, and card `slug`. Invalid pagination or enum values return `422`; a well-formed but unknown identifier returns `404`. Database failures are not converted into fabricated content.

## Publication and release semantics

The query surface is for published knowledge. Publication status controls visibility, not authorization: draft and archived records can be requested without authentication when the caller explicitly supplies that status, while the default remains `published`. This publication contract keeps public results predictable. Source and review fields are exposed where applicable on symbol detail and the `/sources` endpoint; relationship evidence is exposed on symbol detail and the `/relationships` endpoint. Card responses expose card metadata and symbol associations only—they do not retain source relationships or review state.

Readings are generated against the explicit release identifier `knowledge-v1`. This API phase does not silently mix releases. If a future release is introduced, it must be registered, tested, and selected explicitly.

## Compatibility rules

Adding rows, a new tradition, source, symbol, dimension, relationship, or card is backward-compatible and needs no schema migration. A field or enum change is a schema/API change and requires an Alembic revision, model/schema update, tests, and documentation. Keep stable slugs and IDs once clients may reference them.
