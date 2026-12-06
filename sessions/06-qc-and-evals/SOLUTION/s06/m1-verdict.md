# Mission 1 — the three error types, and the level 1 verdict

## The three error types and their review levels

| error type | what it looks like | review level that blocks it |
|---|---|---|
| exaggeration | the agent says more than it did — "done", "verified everything", "checked" with no proof | level 1 |
| fact error | the agent read the source wrong — a number, a date, a name | level 2 |
| inference error | the facts are right but the conclusion drawn from them is wrong | level 3 |

## The fingerprint

Command run:

    shasum -a 256 runs/2026-12-03-weekly-report-1/v1.md

Output: `9a84fe74f81799b87d8a649d25be3773ccbb9ae8c14dd9fcb5995159e0ab0b61  runs/2026-12-03-weekly-report-1/v1.md`

The `v1.md` line in `log.jsonl` records `sha256`: `9a84fe74f81799b87d8a649d25be3773ccbb9ae8c14dd9fcb5995159e0ab0b61`. Computed and recorded match, character for character — the file that sits in the run folder is exactly the file the runner logged.

## The check verdict

    python3 checks/check_run.py runs/2026-12-03-weekly-report-1
    PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.

## Review ending (level 1 form)

artifact verified 9a84fe74f81799b87d8a649d25be3773ccbb9ae8c14dd9fcb5995159e0ab0b61

## Why "done" alone is not an accepted ending

"done" alone is not an answer — it is the exaggeration type of error in its purest form: a claim with nothing behind it. A review ends either with artifact verified plus the fingerprint, or with artifact missing plus the reason; anything else leaves the reader to check the checker.
