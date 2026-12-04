---
description: replay a saved run step by step in front of the camera — REPLAY, with pauses
allowed-tools: Bash, Read
---

This is a **REPLAY** — not a new run. You are presenting a saved run exactly as it happened: the same files, the same seconds, the same results.

The run to present: **$ARGUMENTS** (a folder name inside runs/ or its path)

## How to present — step by step with pauses
1. Print a first line, big and clear:
   `=== REPLAY — <run name> — a saved presentation, not a new run ===`
2. Read `log.jsonl` in the folder — these are the run's steps in order.
3. **Present one step only per reply:**
   - Step heading: `Step N/K — <who> → <to> (<seconds> seconds)`
   - What was done (from `what` and `why`), in the words written in the log itself.
   - If the step is a file: show its first 10 lines verbatim (from the saved folder).
   - If the step is a check: show its saved result from check-*.txt.
   - At the end of the reply one line: `— write "continue" for the next step —`
4. When the steps end: print the run's summary (the number of steps, the total seconds from the log, the saved result of `check_run.py`) and the closing line:
   `=== REPLAY finished — this presented a run that really happened and is saved in the folder ===`

## Strict rules
- **Do not perform any new step or fix anything** — REPLAY is presentation only. Any fix command = a new run with `/run-line`.
- Show the words from the saved files verbatim — no summarizing that improves or changes the truth.
- Inventing a step that is not in log.jsonl is forbidden.
