# FUTURE Trials MVP

## Data model

- `future_trials`: organisation, requirements, location, deadline, and status.
- `future_trial_applications`: player/user application, note, review status, and history.

Duplicate applications are blocked by a database unique constraint on trial and player.

## Authorization

Trial creation and application review are restricted to administrators in the current MVP.
Application submission requires an authenticated player owner.
Yosh limits are checked from the player's real profile age.

## Public behavior

- only open trials with future deadlines are listed;
- the public `/trials` page supports application submission;
- players receive clear login, profile, age, duplicate, and deadline errors;
- no contract or professional selection is guaranteed.

## Remaining verification

Organization identity and academy/club verification should be a separate approved identity field
before opening trial creation beyond the administrator role.
