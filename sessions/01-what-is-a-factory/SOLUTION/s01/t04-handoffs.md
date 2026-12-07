# t04 — watch a factory run on a chain (the weekly-report line)

The run used: `runs/2026-12-03-weekly-report-1` (a real run recorded by the runner — every line
of log.jsonl is written by the runner itself, hand-writing is forbidden).

The handoffs, taken line by line from that run's `log.jsonl` (who -> to — what):

1. coordinator -> log — mode:separate-processes
2. coordinator -> writer — acceptance.md
3. coordinator -> analyst — brief.md
4. analyst -> coordinator — calc_numbers.py
5. coordinator -> analyst — numbers.md
6. writer -> coordinator — v1.md
7. coordinator -> checks — check-v1.txt
8. coordinator -> log — auto-v1.txt
9. reviewer -> coordinator — review-v1.md
10. coordinator -> human — gate.md
11. coordinator -> log — flow.mmd
12. coordinator -> log — check_run

The `/check` result on the run folder, really run:

```
$ python3 checks/check_run.py runs/2026-12-03-weekly-report-1
PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.
```

One line per handoff — would a human have done it?

1. coordinator -> log — mode:separate-processes — would a human have done it? no
2. coordinator -> writer — acceptance.md — would a human have done it? no
3. coordinator -> analyst — brief.md — would a human have done it? no
4. analyst -> coordinator — calc_numbers.py — would a human have done it? no
5. coordinator -> analyst — numbers.md — would a human have done it? no
6. writer -> coordinator — v1.md — would a human have done it? no
7. coordinator -> checks — check-v1.txt — would a human have done it? no
8. coordinator -> log — auto-v1.txt — would a human have done it? no
9. reviewer -> coordinator — review-v1.md — would a human have done it? no
10. coordinator -> human — gate.md — would a human have done it? no
11. coordinator -> log — flow.mmd — would a human have done it? no
12. coordinator -> log — check_run — would a human have done it? no

What the chain shows: the analyst works before the writer — the analyst hands `calc_numbers.py`
to the coordinator (line 4) and `numbers.md` comes back from it (line 5) before the writer hands
over `v1.md` (line 6); the writer builds on the analyst's numbers, not on its own. And the gate
comes last: `gate.md` reaches the human (line 10) after the checks (line 7), the auto review
(line 8) and the independent reviewer (line 9) — the human is the last handoff, not the first.
