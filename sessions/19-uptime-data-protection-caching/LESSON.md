# Session 19 — uptime and data protection: attacks, load, caching, backups and leaks

The full lesson text: your course page for session 19 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The one sentence of the session: **"it is up" is not "it is right"** — a service can answer every request and still be leaking, drowning, stale, or unrecoverable. The sixteen ideas: uptime vs SLO and error budget · DDoS and rate limiting at the edge · the WAF reads HTTP, not ports · token bucket per user · load testing before traffic · spikes and autoscaling · the connection pool (small hurts, big hurts more) · HTTP caching from Redis to the CDN · web cache deception · the 3-2-1 backup and the restore drill · PITR · secrets never in code or CI · logs without tokens or PII · OpenTelemetry: measure once, ship anywhere · incident response: rollback fast, postmortem honestly · dependencies: the vulnerability window grows every day you wait.

The missions (each proves one idea on real repo files or on the clearly marked practice files in `data/`): t01 uptime says nothing · t02 the edge absorbs the flood · t03 rate limit by user, not by IP · t04 the pool math · t05 the four cache layers · t06 web cache deception · t07 the restore drill · t08 no secrets in the code, safe logs. Full steps: `EXERCISE.md`.

**To start:** make your `s19` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/19-uptime-data-protection-caching/check_s19.py <your s19 folder>` — it must print PASS on all eight.
