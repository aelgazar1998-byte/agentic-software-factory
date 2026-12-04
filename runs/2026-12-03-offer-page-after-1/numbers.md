# Offer page numbers — ATL-WM-105 (US market)

- Product: ATL-WM-105
- Price file: prices_us.csv (valid_from 2026-11-01)
- Warehouse: WH-CAI-1 — available = on_hand(28) − reserved(12) = 16
- Category: kitchen-small — Condition: unused — return within 14 days of delivery

| Item | Value |
|---|---|
| the approved price (US market) | $2990 |
| available at warehouse WH-CAI-1 | 16 units |
| return window | 14 days |

## detail of every number (Source + check)

- the approved price (US market) = $2990
  Source: company/prices_us.csv
  check: prices_us.csv ATL-WM-105 price_usd=2990

- available at warehouse WH-CAI-1 = 16 units
  Source: company/stock.csv
  check: stock.csv ATL-WM-105@WH-CAI-1 available=16

- return window = 14 days
  Source: company/policy_rules.csv
  check: policy_rules.csv kitchen-small return_window_days=14
