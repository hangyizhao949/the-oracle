# Data governance

The Oracle treats historical knowledge as an evidence and provenance problem, not as a license to make confident-sounding claims. Every source-backed statement should be traceable to a citable source and a specific supported claim.

## Evidence versus modern interpretation

Historical evidence and modern interpretation receive separate review. Historical evidence covers attestation, original language, translation, dating, attribution, and what a source actually supports. Modern interpretation covers a clearly labeled present-day reflection, usage note, or editorial connection. Approval of one is not approval of the other: a modern interpretation must never be presented as an original text, historical universal, or verified translation.

Use `historical_evidence_review_status` for the evidence track and `modern_interpretation_review_status` for the interpretation track on symbols. Source records have their own `evidence_review_status`. The API and clients should preserve this distinction in labels and explanatory UI.

## No fabricated references

The policy is **no fabricated references**: do not fabricate a book, author, quote, URL, translation, date, or citation key to make a record look complete. If a claim lacks a verified source, record that evidence is pending, keep the record in `draft`, and state the uncertainty in notes or misuse constraints. A placeholder evidence record is not permission to cite it as proof.

## Draft and publication process

New sources, symbols, and cards start as `draft`; traditions, interpretation dimensions, and symbol relationships have no publication-status field in this phase. A normal publication review for publishable records is:

1. Confirm identity fields and stable codes/slugs.
2. Attach real sources and state the exact `claim_supported` for each evidence link.
3. Review historical evidence independently from modern interpretation.
4. Check misuse constraints, relationship type, and visibility implications.
5. Set the relevant review statuses to `reviewed` only when the evidence is adequate; reject or leave pending when it is not.
6. Publish the complete record and its required associations together.

Publishing means public query routes may return the record; a published record still does not erase uncertainty or turn interpretation into evidence. Archiving removes a record from normal public results without deleting its provenance.

## Knowledge release and Reading provenance

Phase 1 publishes against `knowledge-v1`. A Reading stores that release, optional prompt/model versions, and each draw's user-facing text plus card-title and symbol-label snapshots. Those snapshots are intentional provenance: later edits to a card or symbol must not change a completed user's Reading.

An in-progress Reading may be completed by the application service. Once its status is `completed`, the Reading and its draw rows are immutable. Service checks and PostgreSQL triggers enforce the same rule for normal writes, direct SQL, bulk jobs, and future writers. Keep the source card foreign key for lineage, but use snapshots when rendering the historical result.

## Stewardship checklist

- Prefer a narrow, source-backed claim over a broad unsupported summary.
- Keep evidence, translation, contextual reference, and modern interpretation relationship types explicit.
- Preserve review and publication status when exporting or caching data.
- Treat stable IDs, slugs, citation keys, and release identifiers as provenance anchors.
- Record uncertainty instead of filling it with invented references.
