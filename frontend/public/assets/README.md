# Visual asset integration

The global brand is culturally neutral: understated luxury, gentle mystery, warm ivory, restrained ink-green, and generous editorial space. Home, Ask, Draw, and Reveal must not combine Chinese landscapes, Western architecture, astrological instruments, runes, or alchemical objects.

Cultural specificity belongs in Card Detail and Library surfaces. It should emerge from approved, card-specific or tradition-specific artwork—not generic symbols or stereotypes:

- I Ching: classical ink landscapes and flowing natural forms
- Alchemy / Hermetic: Renaissance manuscript and engraving language
- Tarot: classical allegorical illustration
- Nordic Runes / Mythology: stone, forest, weather, and mythic landscape
- Western Astrology: historical celestial atlas and astronomical illustration

## Asset categories

- `brand/` — neutral wordmark, global surfaces, and unified card back
- `atmosphere/` — neutral Home, Ask, Draw, and Reveal environments; later tradition plates
- `cards/` — individual card artwork and future card-specific backgrounds

## Expected future filenames

Neutral global assets:

- `atmosphere/manuscript-environment.webp`
- `atmosphere/manuscript-corridor.webp`
- `atmosphere/reveal-environment.webp`
- `atmosphere/unfolding-scroll.webp` (transparent PNG/WebP is also acceptable)
- `cards/unified-card-back.webp`

Card-specific assets:

- `cards/mountain.webp`
- `cards/emerald-tablet.webp`
- `cards/the-star.webp`

Update `frontend/src/data/artworkManifest.ts` only after an asset is approved. Record its source and rights status there; use `null` when that information is unavailable. Reference images and visual collages must never be copied into the application as page backgrounds.
