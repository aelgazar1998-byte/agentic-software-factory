# offer-page line numbers — Atlas Digital Air Fryer 5 L (ATL-WM-105) — US market — computed from company/

Product name (as-is in the file): Atlas Digital Air Fryer 5 L — category: kitchen-small
Source: company/products.csv
Note: the "5 L" capacity is part of the name text — not a numeric column that gets checked, so there is no check line for it,
and the offer page (v2.md) does not state the capacity as a number — only numbers backed by a check line get published.

The approved price: 2990 USD (valid_from 2026-11-01)
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

Available at warehouse WH-CAI-1: 16 units = on_hand 28 − reserved 12
Source: company/stock.csv
check: stock.csv ATL-WM-105@WH-CAI-1 available=16
check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12

Return policy (kitchen-small): return within 14 days of delivery — condition: unused (window: 14 days)
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
