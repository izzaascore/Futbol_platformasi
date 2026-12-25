# FUTURE Capacity Plan

These are planning estimates, not guaranteed infrastructure measurements.

Assume 5% concurrent users for low-load, 15% for peak, and 30% for live-event spikes.

| Registered users | Concurrent estimate | Database focus | Media | API | Background |
|---|---:|---|---|---|---|
| 1,000 | 50–300 | SQLite is unsuitable for serious concurrent writes; PostgreSQL | <100 GB initially | 1 small instance | Manual/bounded tasks |
| 10,000 | 500–1,500 | PostgreSQL, pagination, indexes | 100 GB–1 TB | 1–2 instances | Dedicated or background process |
| 100,000 | 5,000–15,000 | Read replicas considered | 1–10 TB | 2+ instances plus CDN | Queue and workers |
| 1,000,000 | 50,000–150,000 | Partitioning/sharding feasibility review | Object storage/CDN | Multi-region or layered scaling | Distributed queue |

Required measurements before hosting decisions:

- API requests per second.
- P95/P99 latency.
- PostgreSQL connection count and wait time.
- Database size and index growth.
- Video bytes uploaded per day.
- WebSocket concurrent connections.
- Background retry and queue depth.
- CPU, RAM and disk usage.
- Egress/CDN bandwidth.

No paid provider should be selected before a staging load test and an owner-approved cost ceiling.
