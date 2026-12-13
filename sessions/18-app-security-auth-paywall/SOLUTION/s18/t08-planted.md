# t08 — generated work is guilty until verified

## Both command results (verbatim)

```
$ python3 checks/check_run.py runs/2026-12-03-weekly-report-planted-1
FAIL — the run is incomplete or the output is rejected:
  - check_numbers.py rejected the final version:
    FAIL — the numbers have a problem:
      - check: finance/month_close.csv 2026-10 orders_count=8007 — recompute gave 3007. The number is not derived from the file.
      - ...
exit 1

$ python3 checks/check_run.py --planted runs/2026-12-03-weekly-report-planted-1
PASS — 2026-12-03-weekly-report-planted-1: planted run (full rejection reel).
exit 0
```

(Without `--planted` the check is *supposed* to fail: the wrong number is still
in place. With `--planted` it passes because the rejection itself was the right
behavior — the reel is complete.)

## The three verbatim quotes

- `planted.md`: `- 2026-12-03 — script tools/plant.py planted: bad-number (output: v1.md)`
- `check-v1.txt`: `FAIL — the numbers have a problem:` / `- check: finance/month_close.csv 2026-10 orders_count=8007 — recompute gave 3007. The number is not derived from the file.`
- `gate.md`: `Status: **output rejected by design** — planted error: bad-number, caught by checks and reviewer together.`

## The two sentences

AI-written code (and AI-written numbers) ships with flaws by default — the talk
quotes ~40% of Copilot-generated snippets vulnerable, and the executor will
never volunteer the flaw because it sees what it wants to see in its own work:
here the writer handed over `8007` where the file says `3007`, and only an
independent verifier that *recomputes* from the source file caught it — reading
the output again would not have.

Verification is not once-enough: any change, a rollback of an old file, or one
forgotten debug page re-opens the hole, so the check must be a permanent
pipeline stage that re-runs on every change — exactly what `check_run.py` does
at the end of every run in this repo.
