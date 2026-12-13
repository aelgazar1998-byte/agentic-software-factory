# Mission 3 — the run folder is the checkpoint, and the gate asks first

## The commands and their output (pasted)

```
$ python3 checks/check_run.py runs/2026-12-03-weekly-report-1
PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.

$ python3 sessions/13-agents-in-practice-sdks-computer-use/tools/run_spans.py runs/2026-12-03-weekly-report-1
run folder: runs/2026-12-03-weekly-report-1
log spans: 12
who -> to | what | seconds | exit_code
coordinator -> log | mode:separate-processes | 0.0 | 0
coordinator -> writer | acceptance.md | 0.0 | 0
coordinator -> analyst | brief.md | 0.0 | 0
analyst -> coordinator | calc_numbers.py | 242.96 | 0
coordinator -> analyst | numbers.md | 0.03 | 0
writer -> coordinator | v1.md | 95.07 | 0
coordinator -> checks | check-v1.txt | 0.14 | 0
coordinator -> log | auto-v1.txt | 0.0 | 0
reviewer -> coordinator | review-v1.md | 76.43 | 0
coordinator -> human | gate.md | 0.0 | 0
coordinator -> log | flow.mmd | 0.06 | 0
coordinator -> log | check_run | 0.15 | 0
measured role seconds (spans over 1s): analyst 242.96 + writer 95.07 + reviewer 76.43 = 414.46

gate.md | # Gate — weekly-report
gate.md | Status: output ready — the checks and the [auto] items passed and the independent reviewer said PASS on the [reviewer] items.
gate.md | ready: the final version in the run folder.
gate.md | must approve: the human (factory owner).
gate.md | **Waiting for human approval — nothing leaves without it.**
```

## The rotation quote (run-line.md, point 5)

> **Round 2+ has no old file:** before every spawn the runner rotates `calc_numbers.py`
> and `numbers.md` to an `-rN` copy — whatever passes must be written in that very round.

## The answers

- **12 log spans** in the run, three of them real measured work: analyst 242.96 s,
  writer 95.07 s, reviewer 76.43 s (total 414.46 s), every span with `exit_code` 0.
- **The approval:** the run stops at a gate file that ends
  `**Waiting for human approval — nothing leaves without it.**` — the same shape as the
  SDK approvals that hold a sensitive tool call until a human clicks yes; the decision
  here belongs to the factory owner, not to the agent.
- **What survives if the session dies mid-run:** the folder. brief, acceptance,
  `calc_numbers.py`, `numbers.md`, `v1.md`, the check and review files, the log with
  timestamps, pids and exit codes — all on disk. A fresh process re-runs
  `checks/check_run.py` (the verdict above: PASS, exit 0) and continues from the files,
  not from any memory of the session — durable execution as a folder, not as a feature.

## The sentence

State lives in files on disk and the context starts fresh per role — the run folder is
the checkpoint, the rotation (`-rN`) keeps every round's proof separate, and the gate
keeps the last, most expensive tool call (release) waiting for a human.
