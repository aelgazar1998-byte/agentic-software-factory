# clean report (test fixture — every check must pass it)

Atlas Digital Air Fryer 5 L approved at 2990 USD.
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## November numbers (fictional company — training only)

- November revenue in the US column: 25457850.
  check: finance/month_close.csv 2026-11 revenue_us_usd=25457850
  Source: company/finance/month_close.csv
- November expenses: 1806200 USD.
  check: expenses.csv 2026-11 total_usd=1806200
  Source: company/expenses.csv
- the air fryer available at the Cairo warehouse: 18 units.
  check: stock.csv ATL-AC-030@WH-CAI-1 available=18
  Source: company/stock.csv
