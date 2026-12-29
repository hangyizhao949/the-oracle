# Knowledge schema

The schema separates stable identities, evidence, editorial interpretation, and presentation. Foreign keys prevent orphaned knowledge; `version` and timestamps support auditability. The following tables are introduced by migrations `0002`–`0005`.

## Core entities

| Entity | Purpose | Content guidance |
| --- | --- | --- |
| `traditions` | A named tradition or nested taxonomy node. | Use a stable `code`; parent/child nesting does not assert equivalence between traditions. |
| `sources` | A bibliographic record and the claim it supports. | Include a citation key, source type, and precise `claim_supported`; do not invent references. |
| `symbols` | A symbol situated in one tradition. | Keep historical context, primary-source meaning, misuse constraints, names, and modern interpretation in their distinct fields. |
| `interpretation_dimensions` | A reusable interpretive axis. | Add a stable code and description, then connect it with `symbol_dimensions` and a rationale. |
| `symbol_relationships` | A typed edge between two distinct symbols. | Historical connections require an evidence source; thematic links require editorial description. |
| `oracle_cards` | Stable card identity and publication metadata. | A card has one primary symbol and up to two supporting symbols through `card_symbols`. |

Supporting join tables are `symbol_sources`, `symbol_dimensions`, and `card_symbols`. They carry relationship semantics rather than duplicating source or symbol records.

## Review and publication fields

Sources have `evidence_review_status` and `publication_status`. Symbols independently track `historical_evidence_review_status` and `modern_interpretation_review_status`, plus publication status. New source, symbol, and card records default to `draft` and `unreviewed`; an API query should use published rows by default unless an editorial workflow explicitly requests drafts. Traditions, interpretation dimensions, and symbol relationships do not have review/publication columns in this phase.

The two review tracks are not interchangeable:

- Historical evidence asks whether the attestation, translation, attribution, and claim are supported by an actual source.
- Modern interpretation asks whether a present-day reflection is clearly labeled, bounded, and editorially coherent.

## Adding content without a schema change

Adding a new tradition, source, symbol, interpretation dimension, relationship, or card normally means inserting rows with the existing model and linking rows through the existing join tables. It does **not** require a schema change or new migration. Use stable codes, slugs, and citation keys; preserve existing IDs; keep source, symbol, and card records in draft until review; and run the idempotent seed or an approved import transaction. Traditions and dimensions are taxonomy/reference rows, while relationships carry their type, description, and optional evidence source rather than a separate lifecycle status.

Public visibility follows the existing query contract: traditions are visible when they have a symbol at the requested status; symbol and card records use their own publication status; and relationships are filtered through the visibility of their endpoint symbols and any required evidence source.

Create a migration only for a new field, constraint, enum member, index, or entity. Never encode a new tradition as a new table merely because its vocabulary differs. If a concept cannot fit the existing fields without losing provenance or review separation, document the gap and propose a migration.

## Readings

`readings.knowledge_version` is constrained to the supported release `knowledge-v1`. `reading_card_draws` stores the draw order, spread position, generated sections, and presentation snapshots. A completed Reading is immutable: application services enforce the boundary and migration `0005_readings` adds database triggers for direct SQL, bulk jobs, and future writers. This is the provenance boundary between a historical knowledge release and a user-visible result.
