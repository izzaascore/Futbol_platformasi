# FUTURE Functional Audit

Audit date: 2026-12-17

## Status legend

- Fully functional: real backend persistence and authorization.
- Partially functional: backend exists but frontend/demo/UX gaps remain.
- Frontend only: no durable backend state.
- Mock or demo: hardcoded or simulated data.
- Broken: evidence of incorrect behavior.
- Not implemented: no backend/UI surface.
- Disabled intentionally: intentionally excluded.

| Feature | Component | Backend | Model | Permission | Status | Evidence |
|---|---|---|---|---|---|---|
| Authentication | Login/Register/Telegram | auth.py | User | public/authenticated | Partially functional | Session is mostly JWT-backed; Telegram and fallback behavior need isolated end-to-end verification |
| Player profile | ProfilePage | auth.py, players.py | User, Player | owner/admin | Partially functional | Real player/video fields exist, but profile contains fallback age/city/team UI defaults |
| Player list | PlayersPage | players.py | Player | public/scout | Partially functional | Real API and deduplication exist; some demo/fallback fields remain |
| Football Passport | PlayerPassportPage | players.py | Player, CareerHistory, UserVideo | public read | Partially functional | Real route exists; no separate public/private or identity verification fields |
| Future Trials | TrialsPage | tournaments.py | FutureTrial, FutureTrialApplication | admin creation, player application | Partially functional | Backend validations and migration exist; organization verification and notifications are absent |
| Academy management | Admin/community surfaces | community.py | Academy | admin | Partially functional | Academy CRUD/rating exists; role/dashboard/representative workflow is not complete |
| Scout invitations | PlayersPage/ScoutsPage | scouts.py | ScoutInvitation | scout/admin and invited player | Partially functional | Ownership checks exist; notification/status workflow is limited |
| Player comparison | PlayersPage | community.py/players.py | Player | scout/admin | Mock or demo | UI comparison data and AI results need verified backend evidence |
| Reels | ReelsPage | players.py | UserVideo/GoalSubmission | public | Mock or demo plus real API | Three fallback reels, demo likes/comments and external media exist |
| Messaging | PlayersPage/ProfilePage | none | none | no server ownership | Frontend only | DM and team chat are local React/localStorage state |
| Daily drills | DailyDrillsPage | players.py | DailyDrill/User fields | authenticated player | Partially functional | API and training fields exist; idempotency/history UI need full verification |
| Map | StadiumsPage | community.py | Stadium | public | Partially functional | Real Leaflet/API, explicit GPS, but desktop split layout/detail fields remain incomplete |
| Stadium booking | Stadium card | none | none | public | Frontend only | Navigation links exist; no real booking model/endpoint |
| Tournaments | TournamentsPage | tournaments.py | Tournament, TournamentParticipant | public/admin | Partially functional | Real tournament list and join API, but join ownership/deduplication need review |
| Match center | MatchCenterPage | matches.py | Match, MatchEvent | public/admin | Partially functional | Real state and WebSocket exist; reconnection/heartbeat/instance scaling are incomplete |
| Shop | frontend link removed | shop.py | Shop tables | disabled | Disabled intentionally | Route registration requires SHOP_ENABLED=true |
| Notifications | some UI/server calls | none centralized | none | none | Not implemented | Notification center and preferences do not exist as a unified domain |
| Global search | no page/API | none | none | none | Not implemented | No shared search contract/index |
| Academy verification | no complete UI | partial models | Academy | none | Not implemented | No verified representatives or academy verification lifecycle |
| SEO | index.html/SPA | none | none | public | Partially functional | No sitemap, canonical, public profile meta, or crawler strategy |
| PWA | manifest/icons | none | none | public | Partially functional | PWA icons exist; service worker and private/offline cache policy do not |

