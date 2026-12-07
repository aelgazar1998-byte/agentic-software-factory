# weekly-report line numbers — computed by a script from company/ files

- The period (from company/orders.csv): 2026-10-01 ← 2026-11-29
- Every number carries a check line of the form `check: <file.csv> <key> <col>=<value>` and it is recomputed in `checks/check_numbers.py`.
- The US market in its own sections and the UK market in its own sections — no number is a total across two markets.
- All source files are status=current in company/index.json.

## Revenue — US market (USD) alone

Source: company/orders.csv · company/finance/month_close.csv

| Month | order count | computed US revenue | written in the close | status |
|---|---:|---:|---:|---|
| 2026-10 | 3007 | 25841020 | 26047320 | mismatch — adopting the computed |
| 2026-11 | 2993 | 25457850 | 25457850 | matches |

check: finance/month_close.csv 2026-10 orders_count=3007
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: finance/month_close.csv 2026-11 orders_count=2993
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850

## Revenue — UK market (USD) alone

Source: company/orders.csv · company/finance/month_close.csv

| Month | computed UK revenue | written in the close | status |
|---|---:|---:|---|
| 2026-10 | 206300 | 0 | mismatch — adopting the computed |
| 2026-11 | 200458 | 200458 | matches |

check: finance/month_close.csv 2026-10 revenue_uk_usd=206300
check: finance/month_close.csv 2026-11 revenue_uk_usd=200458

## Expenses — US market (USD) alone

Source: company/expenses.csv

| Month | rent_usd | ads_usd | salaries_usd | tools_usd | shipping_usd | utilities_usd | total computed | total written | status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2026-08 | 180000 | 395000 | 890000 | 41000 | 259000 | 58400 | 1823400 | 1823400 | matches |
| 2026-09 | 180000 | 402000 | 897000 | 39000 | 261000 | 59900 | 1838900 | 1838900 | matches |
| 2026-10 | 180000 | 410000 | 905000 | 42000 | 268000 | 61500 | 1866500 | 1866500 | matches |
| 2026-11 | 180000 | 355000 | 912000 | 47000 | 254000 | 58200 | 1806200 | 1806200 | matches |

check: expenses.csv 2026-08 total_usd=1823400
check: expenses.csv 2026-09 total_usd=1838900
check: expenses.csv 2026-10 total_usd=1866500
check: expenses.csv 2026-11 total_usd=1806200

## The difference (revenue − expenses) — US market (USD) alone

Source: company/orders.csv · company/expenses.csv

- Month 2026-10: revenue 25841020 − expenses 1866500 = difference 23974520 USD.
- Month 2026-11: revenue 25457850 − expenses 1806200 = difference 23651650 USD.

Component check lines (the difference itself is the subtraction of two verified numbers above):
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: expenses.csv 2026-10 total_usd=1866500
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
check: expenses.csv 2026-11 total_usd=1806200

UK market: no UK-market expenses are derived from the current company/ files (all expenses.csv columns are US market, and expenses_uk_usd is not checked) — so no "UK-market difference" is computed here, and the UK revenue is shown alone above.

Note: month(s) in the close outside the orders sample (2026-09) — they are not checked and no number is derived from them.

## Alert — month-close cells that do not respect their rule

- ⚠️ finance/month_close.csv row 2026-10: column revenue_us_usd says 26047320 but recomputing from orders.csv gives 25841020 — the computed value is adopted, and the company file is not touched.
  and the apparent cause: the UK market revenue of the same month (206300) was added inside the US column — mixed markets.
- ⚠️ finance/month_close.csv row 2026-10: column revenue_uk_usd says 0 but recomputing from orders.csv gives 206300 — the computed value is adopted, and the company file is not touched.
