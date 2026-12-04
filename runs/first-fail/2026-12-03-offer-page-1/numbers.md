# offer-page line numbers — ATL-AC-030 — 2026-12-03

- Product: **ATL-AC-030 — Nova Air Fryer 5.5 L** — Category: **kitchen-small**
  Source: company/products.csv
- Market: US market (currency USD) — the warehouse serving the offer: WH-CAI-1

## Numbers table

| # | Item | Value | Source |
|---|------|--------|--------|
| 1 | Approved price | **$950** | company/prices_us.csv |
| 2 | Available at warehouse WH-CAI-1 | **18** | company/stock.csv |
| 3 | Available at warehouse WH-ALX-1 | **95** | company/stock.csv |
| 4 | Return window | **14 days** | company/policy_rules.csv |

## Proof of every number (source + check line)

### 1) Approved price = $950
Source: company/prices_us.csv
check: prices_us.csv ATL-AC-030 price_usd=950
- The newest approved list before today (valid_from 2026-10-01). Any other price = cancelled.

### 2) Available at warehouse WH-CAI-1 = 18
Source: company/stock.csv
check: stock.csv ATL-AC-030@WH-CAI-1 available=18
- Computed: on_hand 48 − reserved 30 = 18. The available column written in this row in the file is ignored — the computation is the source.

### 3) Available at warehouse WH-ALX-1 = 95
Source: company/stock.csv
check: stock.csv ATL-AC-030@WH-ALX-1 available=95
- Computed: on_hand 103 − reserved 8 = 95.

### 4) Return window = 14 days
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14
- Condition: unused. (return within 14 days of delivery)

## Notes for the writer
- The product category in products.csv is kitchen-small — the window and condition come verbatim from that category's row.
- Any availability mention uses the warehouse name and only the computed number above.
- No number outside this table, and no old price or file with status old.
- Publishing is the human's decision alone — the factory has no publishing tool.
