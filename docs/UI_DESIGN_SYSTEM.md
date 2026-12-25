# UI Design System

## Layout

- Desktop: search/list panel and full interactive map.
- Mobile: persistent Back/Search, map viewport, collapsible detail sheet, and bottom navigation.
- Keep controls outside notches and bottom safe areas.

## Controls

- Touch targets are at least 44px tall.
- Modal and sheet actions expose visible focus states.
- Loading, empty, denied-location, and error states remain usable.

## Map

- Preserve Leaflet, but initialize once and clean resources on unmount.
- Re-run `invalidateSize` after layout changes.
- Theme changes replace only the tile layer.
