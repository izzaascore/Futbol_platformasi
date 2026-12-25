# FUTURE Data Lifecycle

## Classes

- Account identity
- Public football profile
- Private contact/address/identity documents
- Media
- Match and training records
- Trial applications
- Scout reports
- Notifications
- Audit logs

## Rules

- Public passport fields must be explicitly allowlisted.
- Youth exact location and personal contact data must be restricted.
- Identity documents require purpose-limited access and retention.
- Deleted data should be soft-deleted unless law or user request requires permanent deletion.
- Media and Telegram file identifiers must not be treated as durable portable identifiers.
- Audit logs are append-oriented and not editable by ordinary admins.
- Analytics must exclude youth private fields and direct identifiers.
