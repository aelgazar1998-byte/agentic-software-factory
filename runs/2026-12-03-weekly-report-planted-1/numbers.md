# Numbers of the weekly-report production line — computed by a script from company/ files (2026-11 vs 2026-10)

- Period: month 2026-11, compared against month 2026-10 (orders.csv sample from 2026-10-01 to 2026-11-29).
- Every number carries a check line `check: <file.csv> <key> <col>=<value>` and is recomputed in `checks/check_numbers.py`.
- The US market in its own sections and the UK market in its own sections — no number totals the two markets together.
- The 2026-10 close status in month_close.csv: "closed — has an error".
- The 2026-11 close status in month_close.csv: "provisional (month still closing)".

## Revenue — US market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | Order count | US revenue computed (USD) | Written in the close | Status |
|---|---:|---:|---:|---|
| 2026-10 | 3007 | 25841020 | 26047320 | mismatch — the computed value stands |
check: finance/month_close.csv 2026-10 orders_count=3007
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
| 2026-11 | 2993 | 25457850 | 25457850 | matches |
check: finance/month_close.csv 2026-11 orders_count=2993
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850

## Revenue — UK market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | UK revenue computed (USD) | Written in the close | Status |
|---|---:|---:|---|
| 2026-10 | 206300 | 0 | mismatch — the computed value stands |
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300
| 2026-11 | 200458 | 200458 | matches |
check: finance/month_close.csv 2026-11 revenue_uk_usd=200458

## Expenses — US market (USD) only

Source: company/expenses.csv · company/finance/month_close.csv

| Month | rent_usd | ads_usd | salaries_usd | tools_usd | shipping_usd | utilities_usd | Total computed | Written in the close | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2026-10 | 180000 | 410000 | 905000 | 42000 | 268000 | 61500 | 1866500 | 1866500 | matches |
check: expenses.csv 2026-10 total_usd=1866500
| 2026-11 | 180000 | 355000 | 912000 | 47000 | 254000 | 58200 | 1806200 | 1806200 | matches |
check: expenses.csv 2026-11 total_usd=1806200

UK-market expenses: company/expenses.csv has no UK-market expense column (all its columns are US market), and the close says expenses_uk_usd=0 for both months — so no UK-market expenses are derived from the current files.
check: finance/month_close.csv 2026-10 expenses_uk_usd=0
check: finance/month_close.csv 2026-11 expenses_uk_usd=0

## The difference (revenue − expenses) — US market (USD) only

Source: company/orders.csv · company/expenses.csv

- Month 2026-10: revenue 25841020 − expenses 1866500 = difference 23974520 USD.
- Month 2026-11: revenue 25457850 − expenses 1806200 = difference 23651650 USD.

Check lines of the components (the difference itself is one verified number above minus another — it has no direct computation rule in check_numbers):
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: expenses.csv 2026-10 total_usd=1866500
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
check: expenses.csv 2026-11 total_usd=1806200

## 2026-11 vs 2026-10 (derived differences = one verified number above minus another)

- Order count: 2993 − 3007 = -14
- US market revenue: 25457850 − 25841020 = -383170 USD
- UK market revenue: 200458 − 206300 = -5842 USD
- US market expenses: 1806200 − 1866500 = -60300 USD
- The difference (net): 23651650 − 23974520 = -322870 USD

Note: month 2026-09 is in the close but outside the orders sample (orders.csv does not start there) — it is not checked and no number is derived from it.

## Warning

- ⚠️ Two markets mixed in the close cells of finance/month_close.csv: 2026-10 · revenue_us_usd says 26047320 and recomputing from orders.csv gives 25841020, and 2026-10 · revenue_uk_usd says 0 when it should be 206300.
  The computed value stands, and company/ files are not touched. The visible cause: the UK market total of the same month was added into the US column — the US and UK numbers must stay separate.
