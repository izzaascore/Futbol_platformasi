# FUTURE 2.0 Progress

## Completed

- Telegram media storage audit and architecture documentation.
- Secure provider interface and local provider foundation.
- Added media and shop environment configuration.
- Shop API disabled by default.
- Map GPS changed from automatic mount behavior to explicit user action.
- Added persistent map Back control and Escape handling.
- Removed the public Shop footer link.
- Added responsive mobile map/list controls and a collapsible stadium detail sheet.
- GPS now requires explicit action and no longer uses IP fallback or continuous watching.
- Added search debounce, AbortController race protection, ResizeObserver, and tile retry.

## Remaining

- Complete provider migrations and unified `MediaAsset` model.
- Finish upload signature and streaming hardening across all endpoints.
- Complete mobile bottom-sheet and live map lifecycle work.
- Run focused security tests and frontend production build.
