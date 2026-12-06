# Mission 3 — the loop is as trusted as its check

## The four checks on the planted run's v1 (`runs/2026-12-03-offer-page-planted-1/v1.md`)

| check | exit | reason line |
|---|---|---|
| check_old_refs | **1** | `v1.md line 6: contains "2490" which comes from an old file (prices/prices_us_2026-05.csv) — the current version is in the index.` |
| check_claims | 0 | PASS — every claim has a source from company/. |
| check_numbers | 0 | PASS — every number is derived from company/ files via check lines. |
| check_policy | 0 | PASS — all decisions follow policy (0 decision lines). |

The caught thing: the planted price **2490**, which comes from the old file `prices/prices_us_2026-05.csv` — the old-price trap.

## The same four checks on the clean v1 (`runs/2026-12-03-offer-page-after-1/v1.md`)

All four exit **0** (check_old_refs: "no old files and no cancelled values", claims, numbers and policy all PASS).

## What one passing check proves — and who defined "good enough"

- One passing check proves **one rule only** — each check covers a single rule, so three passes never un-break the fourth rule: the planted v1 passed claims, numbers and policy and was still broken (and it was right for the run to die on check_old_refs).
- "Good enough" was defined by `acceptance.md`, **written before the work** and copied into the run folder — the loop is only as trusted as that definition, not as the writer's feeling about its own output.
