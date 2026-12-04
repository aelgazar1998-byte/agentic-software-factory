---
description: run a line with a script-planted error — a full rejection reel from the runner
allowed-tools: Bash, Read
---

**The line and the trap:** `$ARGUMENTS` (format: `<line>` and the trap is picked on its own, or `<line> <trap>` — the trap is one of: old-price / bad-number / no-source / accept-illegal)

This is not a run for delivery — it is a **rejection reel**: the runner plants the error with `tools/plant.py` **after the writer and before the reviewer**, and the checks and the reviewer are supposed to reject it. Fixing the output in this run is forbidden no matter what happens.

## Running it
1. From the factory root:
   `python3 tools/run_line.py <line> --planted`   (or `python3 tools/run_line.py <line> --planted <trap>`)
2. The run folder is named `runs/<today-date>-<line>-planted` on its own.
3. How the runner flows: analyst ← writer → `v1.md` ← **the planting by script** (it is recorded in the log) ← the checks on `check-v1.txt` (**they are supposed to fail — exit=1 recorded**) ← the reviewer returns FAIL ← `gate.md` "output rejected by design — planted error: <trap>". (The tester does not run in a planted reel — there is no passing result for it to re-run.)
4. If the checks pass or the reviewer approves a planted error: that is the worst failure possible — the runner exits 1, and review it before anything else.
5. To run in one-chat form: `python3 tools/run_line.py <line> --planted --one-chat` (folder `<date>-<line>-one-chat-planted`).

## After running
- The last thing the runner says: `python3 checks/check_run.py --planted <run-folder>` must PASS — the rejection reel is complete (the error is still in place, the rejection is recorded in the log and the gate, and the map shows red).
