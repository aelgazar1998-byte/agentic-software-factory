# Mission 2 — the three failure buckets, and where this repo blocks each

## The commands and their output (pasted)

```
$ grep -c "^| [0-9]" factory/specs/weekly-report.spec.md
8

$ grep -o "check_[a-z_]*" factory/specs/weekly-report.spec.md | sort -u
check_claims
check_numbers
check_old_refs
check_policy
check_run

$ grep -n "each role in its own process" factory/commands/run-line.md
13:2. The runner is what enforces separation mechanically — **each role in its own process**, built from `RUN_CLI` (default `claude -p`, ...
```

## The bucket table

| bucket from the session | how a long agent fails | where this repo blocks it | evidence |
|---|---|---|---|
| context (amnesia, context rot) | one window fills and the work decays inside it | the runner keeps **each role in its own process** — every role starts a fresh context and reads its state from files (`brief.md`, `numbers.md`, `acceptance.md`), never from an old window | run-line.md point 2; the run folder `runs/2026-12-03-weekly-report-1` holds that state on disk |
| planning (can't size the work) | tries everything in one shot, leaves the app half-built | the spec: `factory/specs/weekly-report.spec.md` — 8 mission rows in order, each with a dependency and an exact check command, agreed before any mission ran | the grep count above = 8 |
| verification (can't judge its own output) | says "done" over something half-working | 4 checks run on v1 inside the loop (`check_old_refs`, `check_claims`, `check_numbers`, `check_policy`), then an independent reviewer, then a tester that re-runs the numbers script; `check_run` is the final word on the whole folder | the grep list above: 5 check names, 4 of them the in-loop four |

## The sentence

Models are bad at judging their own output, so this repo never lets the writer's
verdict be the last one: the loop ends in a reviewer process on a fresh context with
only the output and `acceptance.md`, and a tester that re-runs the numbers — the
verification bucket is not a stronger model, it is a different process.
