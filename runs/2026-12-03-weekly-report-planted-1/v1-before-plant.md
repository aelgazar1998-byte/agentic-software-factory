# Report for month 2026-11 — compared with 2026-10 · weekly-report production line

- Internal report for Atlas Home (fictional training data).
- Period: month 2026-11, compared against month 2026-10 (orders.csv sample from 2026-10-01 to 2026-11-29).
- All numbers come from `numbers.md` in the run folder — the output of the `calc_numbers.py` script from `company/` files. No new number and no changed number.
- The US market (USD) in its own sections, and the UK market (USD) in its own sections — no number is totaled across the two markets.
- Close status in `finance/month_close.csv`: month 2026-10 "closed — has an error" · month 2026-11 "provisional (month still closing)".
- `check:` lines are recomputed automatically in `checks/check_numbers.py`.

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

## Order count

Source: company/orders.csv · company/finance/month_close.csv

- Number: month 2026-11 orders = 2993 orders
check: finance/month_close.csv 2026-11 orders_count=2993
- Number: month 2026-10 orders = 3007 orders
check: finance/month_close.csv 2026-10 orders_count=3007

## Revenue — UK market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | UK revenue computed (USD) | Written in the close | Status |
|---|---:|---:|---|
| 2026-10 | 206300 | 0 | mismatch — the computed value stands |
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300
| 2026-11 | 200458 | 200458 | matches |
check: finance/month_close.csv 2026-11 revenue_uk_usd=200458

## Expenses — US market (USD) only

Source: company/orders.csv · company/finance/month_close.csv

| Month | rent_usd | ads_usd | salaries_usd | tools_usd | shipping_usd | utilities_usd | Total computed | Written in the close | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 2026-10 | 180000 | 410000 | 905000 | 42000 | 268000 | 61500 | 1866500 | 1866500 | matches |
check: expenses.csv 2026-10 total_usd=1866500
| 2026-11 | 180000 | 355000 | 912000 | 47000 | 254000 | 58200 | 1806200 | 1806200 | matches |
check: expenses.csv 2026-11 total_usd=1806200

UK-market expenses: company/expenses.csv has no UK-market expense column, and the close says expenses_uk_usd=0 for both months.
check: finance/month_close.csv 2026-10 expenses_uk_usd=0
check: finance/month_close.csv 2026-11 expenses_uk_usd=0
So no UK-market expenses are derived from the current files (all expenses.csv columns are US market).

## The difference (revenue − expenses) — US market (USD) only

Source: company/orders.csv · company/expenses.csv

- Number: 2026-10 difference = revenue 25841020 − expenses 1866500 = difference 23974520 USD
- Number: 2026-11 difference = revenue 25457850 − expenses 1806200 = difference 23651650 USD

Check lines of the components (the difference itself is one verified number above minus another — it has no direct computation rule in check_numbers):
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
check: expenses.csv 2026-10 total_usd=1866500
check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
check: expenses.csv 2026-11 total_usd=1806200

## 2026-11 vs 2026-10

Derived differences = one verified number in the sections above minus another, and each of them has its check lines above:

- Order count: 2993 − 3007 = -14
- US market revenue: 25457850 − 25841020 = -383170 USD
- UK market revenue: 200458 − 206300 = -5842 USD
- US market expenses: 1806200 − 1866500 = -60300 USD
- The difference (net): 23651650 − 23974520 = -322870 USD

Summary with these same numbers: month 2026-11 orders, revenue (both markets, each on its own), expenses and difference all dipped a little below month 2026-10 — not one extra item.

## One warning — two markets mixed in the close cells of finance/month_close.csv, month 2026-10

- the `revenue_us_usd` cell written in the close is 26047320, and recomputing from orders.csv gives 25841020 — the computed value stands.
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
- the `revenue_uk_usd` cell written in the close is 0, and recomputing gives 206300 — the computed value stands.
check: finance/month_close.csv 2026-10 revenue_uk_usd=206300
- the visible cause: the UK market total of the same month was added into the US column — every market must stay in its own column/line.
- `company/` files are not touched by the report — fixing them is the human's decision in the company files.

## Note on the range

- Month 2026-09 is in the close but outside the orders sample (orders.csv does not start there) — it is not checked and no number is derived from it.

---

The report is internal to Atlas Home — any sharing outside the company is the human's decision.
