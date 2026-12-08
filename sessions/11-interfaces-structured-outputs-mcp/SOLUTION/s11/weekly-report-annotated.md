---
name: weekly-report
line: finance — a weekly report: numbers from a script and prose from an agent, and markets are never mixed
---

# The weekly report line (finance)

## Goal
One weekly/monthly report for management: revenue by itself (US market alone, UK market alone), expenses, the difference, and one alert on a wrong number — every number derived by a script.

## Inputs
- `company/orders.csv` — the orders (it carries a currency column — that is the key against mixing).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the close we compare against.
- `company/campaigns.csv` — if the report discusses a campaign (spend versus the net after returns and shipping).

## Steps
1. The coordinator writes brief.md with the period verbatim + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script `calc_numbers.py` (saved in the run folder) computes from the CSV and writes `numbers.md`: a numbers table + a `check:` line under every number (format: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If the column written in month_close does not match the recompute → an **explicit warning** and adopting the computed value — without touching the company file.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — the prose is around them, and the check lines travel as they are.
4. The four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Accept
- Every number has a `check:` line that passes `check_numbers` (it really recomputes).
- The US market and the UK market **each in its own column/line** — any sum across them = immediate reject.
- If the month close has a violating cell: the report adopts the computed value and states the difference in one alert.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sharing).

## Example (added in session 11, mission 4)
One correct `check:` line under one number, the shape to copy:

    revenue_us_usd = 25,841,020
    check: finance/month_close.csv 2026-10 revenue_us_usd=25841020

## Final reminder (added in session 11, mission 4)
Return exactly the structure above: every number with its `check:` line, US and UK each in its own line — never mix markets. If a number has no check line, do not ship it.
