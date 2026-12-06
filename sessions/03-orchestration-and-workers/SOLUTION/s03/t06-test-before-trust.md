# t06 — test before trust

Step 1 — the real run:

```
python3 checks/check_run.py runs/2026-12-03-weekly-report-1; echo $?
exit 0
```

Step 2 — the scripted archive run (a log written by a script, not by real processes):

```
python3 checks/check_run.py runs/archive-scripted/2026-12-03-offer-page-1; echo $?
exit 1
```

The verbatim line from that run:

```
  - log.jsonl line 3 (role analyst) missing run evidence: start,end,pid,exit_code,attempts,sha256 — a run without evidence is not a run.
```

Step 3 — the whole factory (`zsh test.sh` at the repo root, a few minutes): exit 0, and the last line, verbatim:

```
every check passed and the real runs are present — the factory is ready.
```

The sentence: a log written by the executor itself is not evidence — the writer of the log can write whatever it wants, so "done" counts only when a script the executor does not control (check_run.py, test.sh) re-derives the proof from timestamps, pids, exit codes and file hashes and exits 0.
