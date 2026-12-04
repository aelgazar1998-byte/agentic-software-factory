# offer-page line numbers — ATL-WM-105 (US market)

| Number | Value |
|---|---|
| Approved price (USD) | 2990 |
| Available at warehouse WH-CAI-1 | 16 |
| Return window (days) | 14 |

## Approved price — $2990
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## Availability — 16 units at warehouse WH-CAI-1
available = on_hand − reserved from the same row (computed above, not the ready-made column in the file).
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

## Return policy (category kitchen-small) — 14 days, condition: unused
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
