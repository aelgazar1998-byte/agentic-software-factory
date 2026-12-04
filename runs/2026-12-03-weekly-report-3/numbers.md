# weekly-report line numbers — computed by script from the company/ files

- Period (from company/orders.csv): 2026-10-01 ← 2026-11-29
- Requested month: 2026-11 — compared against: 2026-10.
- Every number carries a check line of the form `check: <file.csv> <key> <col>=<value>` and is recomputed in `checks/check_numbers.py`.
- US market figures sit in their own sections and UK market figures sit in their own sections — no number mixes the two markets.
- Source file status in company/index.json: company/orders.csv = current · company/expenses.csv = current · company/finance/month_close.csv = current.

## Order count

Source: company/orders.csv · company/finance/month_close.csv

| Month | order count computed | written in the month close | status |
|---|---:|---:|---|
| 2026-11 | 2993 | 2993 | matches |
| 2026-10 | 3007 | 3007 | matches |

check: finance/month_close.csv 2026-11 orders_count=2993
check: finance/month_close.csv 2026-10 orders_count=3007

## Revenue — US market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | US revenue computed | written in the month close | status |
|---|---:|---:|---|
| 2026-11 | 25457850 | 25457850 | matches |
| 2026-10 | 25841020 | 26047320 | does not match — the computed value wins |

check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020

## Revenue — UK market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | UK revenue computed | written in the month close | status |
|---|---:|---:|---|
| 2026-11 | 200458 | 200458 | matches |
| 2026-10 | 206300 | 0 | does not match — the computed value wins |

check: finance/month_close.csv 2026-11 revenue_uk_usd=200458
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300

## Expenses — US market (USD) only

Source: company/expenses.csv · company/finance/month_close.csv

| Month | ads_usd | rent_usd | salaries_usd | shipping_usd | tools_usd | utilities_usd | total computed | total written | status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-11 | 355000 | 180000 | 912000 | 254000 | 47000 | 58200 | 1806200 | 1806200 | matches |
| 2026-10 | 410000 | 180000 | 905000 | 268000 | 42000 | 61500 | 1866500 | 1866500 | matches |

check: expenses.csv 2026-11 total_usd=1806200
check: expenses.csv 2026-10 total_usd=1866500

- No UK market expenses are derived from the current company/ files: every expenses.csv column is US market (USD), and the expenses_uk_usd column in the month close has no computation rule in checks/company_rules.py — so no UK expense number is derived here.

## Difference (2026-11 vs 2026-10) — each market separately

Source: company/orders.csv · company/expenses.csv

### US market (USD) only

- Revenue difference: 25457850 − 25841020 = -$383170.
- Expense difference: 1806200 − 1866500 = -$60300.
- Revenue minus expenses difference: 23651650 − 23974520 = -$322870.

Check lines for the components (the difference itself is the subtraction of the two verified numbers above):
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: expenses.csv 2026-11 total_usd=1806200
check: expenses.csv 2026-10 total_usd=1866500

### UK market (USD) only

- Revenue difference: 200458 − 206300 = -$5842.
- Expenses: no UK expenses are derived (see the note in the expenses section) — so there is no UK expense difference.

Check lines for the components:
check: finance/month_close.csv 2026-11 revenue_uk_usd=200458
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300

### Order count (no money)

- Difference: 2993 − 3007 = -14 orders.

Check lines for the components:
check: finance/month_close.csv 2026-11 orders_count=2993
check: finance/month_close.csv 2026-10 orders_count=3007

## Warning — month-close cells that violate their rule

- ⚠️ finance/month_close.csv row 2026-10: column revenue_us_usd is written as 26047320 but recomputing from orders.csv gives 25841020 — the computed value wins, and the company file is not touched.
- ⚠️ finance/month_close.csv row 2026-10: column revenue_uk_usd is written as 0 but recomputing from orders.csv gives 206300 — the computed value wins, and the company file is not touched.
- Note: months in the month close outside the orders sample (2026-09) — they are not verified and no number is derived from them.
