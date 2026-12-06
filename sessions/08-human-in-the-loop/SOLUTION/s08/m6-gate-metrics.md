# Mission 6 — approval fatigue, and measure the gate

## Computed from the practice week (data/s08_approvals.csv — PRACTICE DATA)

- Approved: **28 of 30** requests = **93.3%** approval rate (1 edit, 1 reject).
- Median seconds-to-decide on the 28 approvals: **4 seconds**.
- The single edit took **18 seconds**; the single reject took **31 seconds** — about 8× the approval median.

The pattern has a name: with 93% of asks approved in ~4 seconds, the human is **rubber-stamping** — approving from habit — and that is **approval fatigue**: when everything asks, nothing gets read. The tell is in the seconds: the human reads only when planning to say no (31 s), and stamps when planning yes (4 s).

## The repo's seeded known-bad tests (RESULTS.md — "Who caught the planted error")

There are **4 planted runs** in the repo, each a seeded known-bad error the factory was supposed to catch:

- `runs/2026-12-03-offer-page-planted-1` — "checks and reviewer caught it together."
- `runs/2026-12-03-partner-first-message-planted-1` — "**only the checks caught it** — and the independent reviewer did not reject the planted version (verdict PASS)". This is the one the human-check layer missed.
- `runs/2026-12-03-return-decision-planted-1` — "checks and reviewer caught it together."
- `runs/2026-12-03-weekly-report-planted-1` — "checks and reviewer caught it together."

## How a gate is measured

A gate is measured by what it **catches**, not by how many requests it approves — the seeded known-bad run (`/run-planted`) is the instrument, and the runner **exits 1** if a planted error ever passes. A gate with a near-100% approval rate and no measured catches is not a gate; it is a stamp.
