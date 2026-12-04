# Offer page numbers — ATL-WM-105 (US market)

| Item | Value |
|---|---|
| Approved price (USD) | 2990 |
| Price valid from | 2026-11-01 |
| Available at warehouse WH-CAI-1 | 16 |
| on_hand stock (WH-CAI-1) | 28 |
| reserved (WH-CAI-1) | 12 |
| Return window (kitchen-small) | 14 days |
| Return condition (kitchen-small) | unused |

Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990
check: prices_us.csv ATL-WM-105 valid_from=2026-11-01

Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
