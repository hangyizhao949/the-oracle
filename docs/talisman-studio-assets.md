# Talisman Studio asset ingestion

Artwork is intentionally separate from cultural records. Put approved files under
`frontend/public/assets/talisman/growth/` for the existing supplied Growth set, or
`frontend/public/assets/talisman/batch2/` for the 29-asset MVP package. Together
with the existing `bamboo_001`, this is the 30-asset prototype library. Register every file in
`frontend/src/data/artworkManifest.ts` before exposing it in a composition.

Each manifest entry records an ID, path, intended use, dimensions, focal points,
provenance, rights status, semantic role, and whether it is available or still
pending. Missing files remain `placeholder`/`pending`; they are not silently
replaced with geometric artwork and their compositions stay disabled in the
gallery.

Recommended ingestion steps:

1. Preserve the original source file outside the repository and record its source
   and license status. Do not invent provenance or historical attribution.
2. Copy the approved transparent PNG/WebP into `frontend/public/assets/...`.
3. Add its manifest entry with native pixel dimensions, focal points, and a
   semantic layer (`background`, `wash`, `primary`, `supporting`, or
   `foreground`).
4. Run the frontend tests and production build. Inspect alpha edges for neighboring
   artwork contamination, especially when an image was exported from a larger
   composition.
5. Mark a composition available only when every required asset is present and
   visually reviewed.

Batch 2 was ingested from `oracle_batch2_assets.zip`. Its bundled `manifest.json`
and `README.txt` are preserved beside the PNGs. The package reports native crop
dimensions, RGBA status, and a 12px crop-edge feather; neighboring motif or halo
residue may remain and must be reviewed in composition context. The supplied files
are internal AI-generated/procedurally prepared MVP artwork. They are
prototype-approved only; they are not historical artifacts and do not yet have
commercial-clearance or final visual-QA status.

Stable recipe IDs such as `mountain_001`, `wash_001`, and `paper_001` remain in
place. Their files now point to the new distant-mountain, ink-wash, and xuan-paper
crops, so saved drafts and recipe references do not change. Hyphenated recipe IDs
are aliases to the corresponding underscored package files. All twelve recipe
compositions are enabled because their required package assets are present; this
does not imply cultural review or production approval.
