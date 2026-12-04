---
description: the fair comparison — one process does everything + an independent reviewer in its own process
allowed-tools: Bash, Read
---

Goal: prove by measurement that work without separation costs quality — exactly the same acceptance criteria, but **one process doing everything** (the log records that separation here is written instruction, not enforced), followed by an **independent reviewer in its own process**.

**The requested line:** `$ARGUMENTS`

## Running it
1. From the factory root:
   `python3 tools/run_line.py <line> --one-chat`
2. Run folder: `runs/<today-date>-<line>-one-chat-<number>` (the runner picks the lowest free number).
3. How the runner flows: one process writes `calc_numbers.py` + `v1.md` + `self-review-v1.md` (its first line verbatim: "Self-review from the same session — separation here is written instruction, not enforced") ← the runner runs the script and saves `numbers.md` ← the checks ← **the reviewer in its own process** takes only two paths (the output + `acceptance.md`) → `review-v1.md` PASS or FAIL ← tester → `test-v1.md` PASS or FAIL ← fix rounds capped at 3 ← `gate.md`.
4. **Both verdicts are kept together:** the self-verdict (`self-review-v1.md` — from the same process, declared debt) + the independent verdict (`review-v1.md` — a forced different pid).
5. The log follows the factory's usual rules: every line with its evidence (seconds/start/end/pid/exit_code/sha256), written by the runner only.

## After running
- `python3 checks/check_run.py <run-folder>` must PASS — that is the run the factory compares against fairly: the same acceptance, real seconds, and a clean reviewer context.
