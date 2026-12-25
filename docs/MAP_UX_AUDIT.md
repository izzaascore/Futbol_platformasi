# Map UX Audit

## Findings

- The map previously requested device location during mount.
- The selected-stadium card could cover the mobile map.
- Back behavior was not explicit on the map surface.
- Leaflet map initialization and cleanup needed lifecycle verification.
- Search currently covers name/address only.
- Tile attribution and theme switching need continued verification.

## Fixes in progress

- GPS now starts only after pressing `Joyimni Topiş`.
- GPS denial does not trigger an undocumented location fallback.
- A persistent Back control was added.
- Escape closes selected detail or route modal before page navigation.
- Page scroll is restored on unmount.
- The map has a mobile map/list switch and collapsible detail sheet.
- Stadium search is debounced and stale API responses are aborted.
- Leaflet resizes after layout changes and tiles retry transient loading failures.
