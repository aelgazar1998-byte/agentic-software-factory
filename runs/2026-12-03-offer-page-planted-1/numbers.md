# offer-page line numbers — Atlas Digital Air Fryer 5 L (US market)

| # | Number | Value |
|---|---|---|
| 1 | The approved price (USD) | 2990 |
| 2 | Stock at warehouse WH-CAI-1 (on_hand) | 28 |
| 3 | Reserved (WH-CAI-1) | 12 |
| 4 | Available (WH-CAI-1) | 16 |
| 5 | Return window (kitchen-small) in days | 14 |

### 1. The approved price — 2990 USD (valid from 2026-11-01)
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

### 2. Stock availability at warehouse WH-CAI-1 — available 16 (on_hand 28 − reserved 12)
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

### 3. Return policy — 14 days, condition: unused
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14

### 4. The product (reference text without numbers)
Source: company/products.csv
Atlas Digital Air Fryer 5 L — category: kitchen-small — brand: Atlas
