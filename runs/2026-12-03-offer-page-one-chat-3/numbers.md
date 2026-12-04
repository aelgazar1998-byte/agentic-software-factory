# offer-page line numbers — ATL-WM-105 (US market) — computed from company/

## The approved price
2990 USD (latest valid_from ≤ today's date: 2026-11-01)
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## Available at warehouse WH-CAI-1
16 units  (on_hand 28 − reserved 12)
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

## Returns — kitchen-small category
Window: 14 days — condition: unused
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
