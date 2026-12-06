# t01 — the steps are the bill

Sanity: `python3 checks/check_run.py runs/2026-12-03-offer-page-1` — PASS (the run is a real, checked run).

Script output on `runs/2026-12-03-offer-page-1/log.jsonl`:

```
lines: 17
distinct who roles: 4          (coordinator, analyst, writer, reviewer)
sum of seconds: 513.19
writer versions delivered: 2   (v1, v2)
deliveries rejected: 1         (the reviewer rejected v1)
```

Per-role seconds: coordinator 0.35 · analyst 77.36 · writer 175.69 · reviewer 259.79.

Why the bill grows with the steps: each line of the log is another billed call to a model, so a task that finishes in 17 steps pays 17 times — the price of one call barely moved, but the step count is what multiplied the bill.
