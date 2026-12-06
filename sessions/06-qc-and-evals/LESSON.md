# Session 06 — QC and evals: who checks the checker

The full lesson text: your course page for session 06 (study notes + script). The hands-on exercise: `EXERCISE.md`. Sources behind the ideas: the Rexmore talk on the three review levels, the WorkOS workshop on verification, the Browserbase and Microsoft talk on verifiers, the Google Developers blog on evals, and the Shopify Engineering blog on the learning loop.

What the session teaches: agents fail in three ways — they overclaim, they get facts wrong, they infer wrong — and each way has its own review level: exact work orders with a fingerprint (level 1), independent extraction against a control total (level 2), cold reviewers with roles and reasons to find fault (level 3). A judge is confident and wrong until you calibrate it against people; "looks good" is not a test; and the check that decides is a command, not a paragraph.

The seven missions (each proves one idea on real repo files or on practice data under `data/`):

1. Mission 1 — the three error types and the level 1 verdict: fingerprint a delivered report and end the review the only two ways allowed.
2. Mission 2 — control totals, two extractions, and the third agent: what a diff exposes and what only the printed total settles.
3. Mission 3 — the cold reviewer with a reason to find fault: the buried renewal clause that the writer's self-audit approved around.
4. Mission 4 — fan-out with a control total, on the real books: one invoice of 18 breaks the total by 24,000 USD.
5. Mission 5 — a script instead of a paragraph: the command that decides, exit 0 or exit 1, and the outcome as the finish line.
6. Mission 6 — the red pen before any number: one trace, four flaws, and the assertions that become the check.
7. Mission 7 — the rubric, the two experts, and kappa 0.2: measure whether your own grader is ambiguous, then degrade one sample on purpose.

Ideas 4, 7, 8, 9, 10, 11, 12, 14, 15, 16, 19 and 20 of the lesson (verification as the foundation, the confident judge, outcome driven development, the verifier principles, auto research, the vibe check, critical user journeys, measuring the full stack, the change rhythm, the integration gates, the learning loop, gist compression) have no hands-on proof in this repo — they are context for why the paper matters.

The one command to start: open Claude Code in the repo folder and run `claude`, then work through `EXERCISE.md` — a script (`check_s06.py`) scores your `s06/` folder when you are done.
