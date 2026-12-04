# GENERIC — the "recurring management report" line (no specific company)

This is the line in general form — it fits any recurring report: weekly, monthly, quarterly. The applied version is in `EXAMPLE.md`.

## The idea
A numbers report breaks in two ways: an invented or beautified number, and mixing units/markets/periods. This line enforces: **every number comes from a script, the prose belongs to an agent, and one unit per line.**

## Inputs (general form)
- A raw activity log (sales, orders, tickets…) with a clear unit/market/period column.
- Expenses or costs aggregated over the same period.
- An official close/comparison file to verify against (if it holds a historical error — the difference exposes it).

## Roles and deliverables
| Who | Delivers | Why |
|---|---|---|
| coordinator | brief with the period verbatim + acceptance criteria | "last month" alone is ambiguous |
| analyst | a saved script + a numbers file | the script itself is the evidence — nobody asks where a number came from |
| writer | the report | prose around finished numbers — a new number is forbidden |
| checks | PASS/FAIL with the reason | recomputes every check line |
| reviewer | independent judgment | judges by the criteria written before the work |
| human | approval to share | any report leaving the company is the human's decision |

## Checks (general form)
1. Every number is recomputed from the raw data — if it was computed wrong, the check rejects with both numbers together.
2. Units/markets are separated — any mixing (two markets summed in one column) is rejected.
3. The period is stated verbatim in every section.
4. If the official file holds an error: the report adopts the computed value and states the difference — without fixing a file it does not own.

## The human decision
Sharing outside the company (email, showing to a partner, publishing) — the human's decision.

## What breaks the line
- "A cell that does not sum": a wrong written total → if the report takes it as it is, the number is copied into every later report.
- Two markets/units summed in one column (the most common month-close error).
- Beautifying a number ("performance improved" with no number from the script saying it).

## How to move it to another department
1. Define the raw activity log + the reporting period.
2. Write one saved calculation script — it is the single source of numbers.
3. Add a recompute check + a "units separated" check.
4. Copy `_template`: acceptance items are written before the work, and the reviewer receives only the criteria and the output.
