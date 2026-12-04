# offer-page line numbers — ATL-WM-105 (US market) — 2026-12-03

Product: Atlas Digital Air Fryer 5 L — category: kitchen-small — Source: company/products.csv

| # | Item | Value | Key | Source |
|---|-------|--------|---------|--------|
| 1 | Approved price | $2990 | ATL-WM-105 | company/prices_us.csv |
| 2 | Available at warehouse WH-CAI-1 | 16 units | ATL-WM-105@WH-CAI-1 | company/stock.csv |
| 3 | Return window | 14 days | kitchen-small | company/policy_rules.csv |

## 1) The approved price: $2990
valid from 2026-11-01 (the latest valid_from ≤ today's date) — any other or cancelled price is rejected.
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## 2) Availability at warehouse WH-CAI-1: 16 units
available = on_hand − reserved = 28 − 12 = 16
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 available=16
check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12

## 3) Return policy (kitchen-small): 14 days
window: 14 days · condition: unused · note: return within 14 days of delivery
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
