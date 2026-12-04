# offer-page production line numbers — ATL-WM-105 (US market) — warehouse WH-CAI-1

## The approved price
2990 USD — valid from 2026-11-01
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## Availability in warehouse WH-CAI-1
available = on_hand − reserved = 28 − 12 = 16
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

## Return policy — kitchen-small category
Window: 14 days from delivery — condition: unused
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
