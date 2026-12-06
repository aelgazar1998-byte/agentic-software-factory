# Mission 2 — inside every node there is a loop

## Rounds before and after the brief fix (RESULTS.md, per-run table)

- Before the fix (`2026-12-03-offer-page-1`, `-2`, `-3`): rounds **2 · 2 · 1** — two runs needed a second lap.
- After the fix (`2026-12-03-offer-page-after-1`, `-2`, `-3`): each run took **1 round** (1 · 1 · 1) — the loop closed on the first lap every time.

## The reviewer's reason on item 5 (runs/2026-12-03-offer-page-1/review-v1.md)

Copied verbatim: "two numbers on the page have no "check:" line with the same number: **"5 L"** (in the title and the product line — products.csv has no check for product capacity) and **"2026-11-01"** (the price validity date — no check for the date line). The other numbers are covered: 2990 · 16 · 28 · 12 · 14 all have source + check."

That reason is the loop turning: the work came back with named defects, the writer fixed them, and v2 passed.

## The two files that record one lap

- `review-v1.md` — the verdict that sends the work back (the review node's output).
- `log.jsonl` — the delivery record: who handed what to whom, why, the result, the seconds.

## Deterministic outside, adaptive inside

From the outside the line is deterministic — analyst → writer → checks → reviewer → tester → gate always in the same fixed order; on the inside the writer node is adaptive — it takes the review notes and retries until the work is good enough to pass.
