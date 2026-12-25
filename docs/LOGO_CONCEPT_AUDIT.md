# FUTURE Logo Concept Audit

## Existing assets

- `frontend/public/images/future_crest.jpg`
- `frontend/public/images/future_icon.jpg`
- `frontend/public/images/futuro_crest.jpg`
- `frontend/public/images/futuro_icon.jpg`
- `frontend/public/favicon.svg`
- `frontend/public/manifest.json`

All four JPEG assets are 1024 x 1024 px and are still used by active UI references or PWA configuration.
The existing eagle and football artwork is visually rich, but it relies heavily on 3D metallic detail and can lose clarity at small sizes.
The public `favicon.svg` is a separate generic-style mark and does not currently represent FUTURE consistently.

## Three concept directions

1. Concept A - F monogram: strongest small-size readability and fastest modern sports-tech interpretation.
2. Concept B - geometric eagle: preserves the eagle idea while reducing it to a compact symbol.
3. Concept C - pitch shield: strongest scouting and academy meaning, but more enclosed and detailed.

Concept previews are stored in `docs/logo-concepts/` and are not connected to production routes or PWA assets.

## Owner decision required
Concept A was selected by the project owner on 2026-12-16.
The approved direction is a compact FUTURE F monogram using the active dark, white, and emerald palette.

## Acceptance criteria after approval

- SVG primary, horizontal, symbol, light, dark, and monochrome variants.
- 16, 24, 48, 192, and 512 px readability checks.
- Transparent and monochrome variants.
- PWA maskable safe zone and correct icon dimensions.
- Active references updated consistently.
- Standard Vite/generic and unused FUTURE asset references removed.
