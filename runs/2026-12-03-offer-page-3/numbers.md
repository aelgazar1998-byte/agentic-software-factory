# offer-page line numbers — ATL-WM-105 (US market) — 2026-12-03

| Item | Value |
|---|---|
| Product | ATL-WM-105 — Atlas Digital Air Fryer 5 L |
| Approved price | $2990 |
| Price valid from | 2026-11-01 |
| Warehouse | WH-CAI-1 |
| on_hand | 28 |
| reserved | 12 |
| Available (on_hand − reserved) | 16 |
| Return category | kitchen-small |
| Return window | 14 days |
| Return condition | unused |

## Sources and checks

**Approved price: $2990** (valid from 2026-11-01)
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

**Available at warehouse WH-CAI-1: 16 units** = on_hand 28 − reserved 12
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12
check: stock.csv ATL-WM-105@WH-CAI-1 available=16

**Return window (kitchen-small): 14 days — condition: unused** (return within 14 days of delivery)
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
