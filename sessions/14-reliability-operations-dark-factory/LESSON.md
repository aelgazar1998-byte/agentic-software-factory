# Session 14 — reliability and operations: retries, batch, observability and the dark factory

The full lesson text: your course page for session 14 (study notes + script). The hands-on exercise: `EXERCISE.md`.

What the session teaches: a production system expects failure and sorts every error into two piles — wait and retry (rate limit, overloaded, timeout, and a 200 that died mid-stream) or stop at once (bad request, auth, and the spend cap that only looks like a rate limit — read the type and code in the body, not the status alone). The wait itself is engineering: retry-after from the provider wins, exponential backoff with jitter spreads the herd, and the loop you own (max_retries zero, a budget check before every paid call, a cap on the clock, a fallback after the stop list) beats the hidden SDK default that turns one question into nine paid calls. Offline work goes to the batch API: half the money, every response matched by its custom_id (never by order of arrival), four result states handled one by one, and a store step idempotent enough to re-apply twice. Observability is three signals — logs for what happened, metrics for how much, traces for how — and aggregates like tokens belong in metrics, never summed from spans. Multi-agent designs pay more calls for more coverage, fail in known modes (specification, inter-agent, verification), earn teams only below a headroom, and stay sane with one writer. The dark factory replaces review with validation: the builder's claims weigh zero, the test suite is the mold that shapes every part, the loop closes on its own error signal, and the human judges only what a rule cannot.

The six missions (each proves ideas from the session on real repo files or on practice data; one deliverable per mission in your s14/ folder):

1. Mission 1 — ideas 1 and 2: the five kinds of errors, and the 429 that waiting cannot fix.
2. Mission 2 — ideas 3 and 4: the wait is engineering: backoff, jitter, budget, cap, fallback.
3. Mission 3 — ideas 5, 6 and 7: the batch: half the money, matched by id, idempotent.
4. Mission 4 — ideas 8, 9 and 10: logs, metrics, traces — from the factory's own log.
5. Mission 5 — ideas 11, 12, 13 and 14: when multi-agent helps, and how it fails here.
6. Mission 6 — ideas 15 and 16: the dark factory: validation instead of review.

**To start:** make your s14/ folder next to the repo, run `python3 sessions/14-reliability-operations-dark-factory/tools/classify_errors.py sessions/14-reliability-operations-dark-factory/data/api_errors.jsonl` once — the session in one scan — then do the missions in `EXERCISE.md` and score yourself: `python3 sessions/14-reliability-operations-dark-factory/check_s14.py <your s14 folder>` — it must print PASS on all six.
