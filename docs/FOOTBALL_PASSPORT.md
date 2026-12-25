# Football Passport MVP

## Public page

The public passport route is `/players/:playerId/passport`.

It displays:

- player identity name and public photo;
- position;
- age category, never an exact public age;
- city;
- backend-calculated OVR;
- verified goal count;
- career history;
- approved highlight videos only;
- badges;
- identity verification and skill verification status.

Private exact address, phone, and internal IDs are not included.

## Actions

- share via the Web Share API or clipboard fallback;
- print or save as PDF from the browser;
- open from the football player detail modal.

## Verification boundaries

The passport does not claim identity KYC or skill approval unless a separate verified field is explicitly available.
Career, OVR, goals, and videos remain sourced from existing backend models.
