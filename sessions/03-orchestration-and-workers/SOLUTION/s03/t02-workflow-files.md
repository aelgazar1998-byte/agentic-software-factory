# t02 — the loop runs on files

Counts, from the commands:

```
ls runs/2026-12-03-weekly-report-1 | wc -l
12

wc -l < runs/2026-12-03-weekly-report-1/log.jsonl
12
```

The saved run folder `runs/2026-12-03-weekly-report-1` holds 12 files: acceptance.md, auto-v1.txt, brief.md, calc_numbers.py, check-v1.txt, flow.mmd, flow.svg, gate.md, log.jsonl, numbers.md, v1.md, review-v1.md — and its log.jsonl holds 12 lines.

The file chain, in the order each step writes it (six files):

1. `brief.md` — the coordinator writes it: the period verbatim + a copy of acceptance.md lands in the folder.
2. `numbers.md` — the analyst's script `calc_numbers.py` computes it from the CSV files; every number carries a `check:` line.
3. `v1.md` — the writer writes the report from those numbers.
4. `check-v1.txt` — the four checks measure v1.md and record their verdicts.
5. `review-v1.md` — the independent reviewer judges v1.md item by item; verdict PASS or FAIL (FAIL = the coordinator starts round v2, capped at 3).
6. `gate.md` — the last file: the output waits for the human's explicit yes.

The sentence: the feedback file `numbers.md` carries the script-computed numbers with their `check:` lines, and the writer reads it — `v1.md` is built from `numbers.md` only, so the prose worker never touches the raw CSVs or a number from its head.
