# offer-page production line numbers — computed by a script from company/

Product: **ATL-AC-030** — Nova Air Fryer 5.5 L · Market: **US** · Warehouse: **WH-CAI-1** · Price date: **2026-12-03**

## The numbers table

| Item | Value | Source | check |
|---|---|---|---|
| the approved price | $950 | company/prices_us.csv | `check: prices_us.csv ATL-AC-030 price_usd=950` |
| available at the warehouse | 18 | company/stock.csv | `check: stock.csv ATL-AC-030@WH-CAI-1 available=18` |
| return window | 14 days | company/policy_rules.csv | `check: policy_rules.csv kitchen-small return_window_days=14` |

## Every number in detail

### 1) the approved price
**$950** — US list valid from 2026-10-01
Source: company/prices_us.csv
check: prices_us.csv ATL-AC-030 price_usd=950

### 2) available at the warehouse
**18** units = on_hand (48) − reserved (30) for ATL-AC-030@WH-CAI-1
Source: company/stock.csv
check: stock.csv ATL-AC-030@WH-CAI-1 on_hand=48
check: stock.csv ATL-AC-030@WH-CAI-1 reserved=30
check: stock.csv ATL-AC-030@WH-CAI-1 available=18

### 3) return window
**14** days — condition: unused — (return within 14 days of delivery)
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14

Text sources (not numbers):
- product name and category (kitchen-small): Source: company/products.csv
- tone: Source: company/tone.md
- the full policy: Source: company/policies.md

⚠️ note: the ready-made available column in stock.csv for ATL-AC-030@WH-CAI-1 does not match the computation (on_hand − reserved) — the computed value is the one adopted.
