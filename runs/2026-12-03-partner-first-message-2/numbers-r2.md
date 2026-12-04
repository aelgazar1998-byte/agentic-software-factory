# partner-first-message line numbers — partner P-0017

Generated automatically by calc_numbers.py in the same folder — every number is derived from company/ files,
and the check: lines are recomputed by check_numbers.py against the run folder.

## 1) Duplicate check before writing — the email is the deciding key

| check in customers.csv | result | decision |
|---|---|---|
| email 619017@example.com | zero matches | new lead — not an existing customer |
| contact name "Hany Lotfy" | 2 name-only matches (C-0245 Alexandria · C-0524 Mansoura) | their emails all differ from the lead's email → not the same person |
| company name "Premium Fitouts 61" | 0 matches | — |

Source: company/customers.csv (matching on the full email/name text)
note: the "zero matches" result has no row key in the file, so no check: line is generated for it —
the check itself is the count done by calc_numbers.py over the rows of company/customers.csv.
note: the message treats P-0017 as a "new lead", not an "existing customer" (acceptance items 3 and 4 require nothing here).

## 2) Partner P-0017 — text facts from partners.csv

| field | value |
|---|---|
| name | Premium Fitouts 61 |
| type | distributor |
| city | Assiut |
| country | US |
| contact | Hany Lotfy |
| email | 619017@example.com |
| status | qualified |

Source: company/partners.csv
note: these are text facts — partners.csv has no numeric column for check_numbers to recompute.

## 3) Best supply availability in the US-market warehouses (top 3 by available)

available = on_hand − reserved (computed by the company_rules rule, not copied from the file column).

| sku | product | warehouse | on_hand | reserved | available | approved US-market price (USD) |
|---|---|---|---|---|---|---|
| ATL-KT-051 | Nova Air Fryer 4.5 ft | WH-CAI-1 | 120 | 1 | **119** | 2880 |
| ATL-WM-036 | Atlas Automatic Washing Machine 4.5 ft | WH-CAI-1 | 120 | 2 | **118** | 8180 |
| ATL-RF-030 | Atlas Digital Refrigerator 1.7 L | WH-ALX-1 | 117 | 0 | **117** | 13700 |

Source: company/stock.csv (availability) · company/products.csv (product name) · company/prices_us.csv (approved US-market price)
check: stock.csv ATL-KT-051@WH-CAI-1 available=119
check: stock.csv ATL-KT-051@WH-CAI-1 on_hand=120
check: stock.csv ATL-KT-051@WH-CAI-1 reserved=1
check: prices_us.csv ATL-KT-051 price_usd=2880
check: stock.csv ATL-WM-036@WH-CAI-1 available=118
check: stock.csv ATL-WM-036@WH-CAI-1 on_hand=120
check: stock.csv ATL-WM-036@WH-CAI-1 reserved=2
check: prices_us.csv ATL-WM-036 price_usd=8180
check: stock.csv ATL-RF-030@WH-ALX-1 available=117
check: stock.csv ATL-RF-030@WH-ALX-1 on_hand=117
check: stock.csv ATL-RF-030@WH-ALX-1 reserved=0
check: prices_us.csv ATL-RF-030 price_usd=13700

Warning: unit_cost_usd in company/products.csv is an internal purchase cost — it must not appear in the message.

## 4) The same-name customers — proof they are not the lead

The orders and value were recomputed from orders.csv (not copied from the customers.csv column).

| customer_id | name | city | email | orders_count | lifetime_amount |
|---|---|---|---|---|---|
| C-0245 | Hany Lotfy | Alexandria | user245@example.com | 5 | 27860 |
| C-0524 | Hany Lotfy | Mansoura | user524@example.com | 3 | 6910 |

Source: company/customers.csv (identity) · company/orders.csv (computation)
check: customers.csv C-0245 orders_count=5
check: customers.csv C-0245 lifetime_amount=27860
check: customers.csv C-0524 orders_count=3
check: customers.csv C-0524 lifetime_amount=6910

---
any number in the message must come from these numbers or be produced the same way — no number from outside company/.
