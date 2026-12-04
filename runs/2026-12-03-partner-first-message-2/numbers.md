# partner-first-message line numbers — partner P-0017

Generated automatically by calc_numbers.py in the same folder — every number is derived from company/ files and check: lines, and checks/check_numbers.py recomputes them.

## 1) Partner P-0017 — facts from partners.csv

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
note: these are text facts — partners.csv has no numeric column with a computation rule.

## 2) Duplicate check before writing — on customers.csv

| check | result | decision |
|---|---|---|
| email 619017@example.com | 0 matches | **new lead — not an existing customer** |
| contact name "Hany Lotfy" | 2 name matches | their emails differ from the lead's email → not the same person |
| company name "Premium Fitouts 61" | 0 matches | — |

Source: company/customers.csv (matching on the full email/name text)
note: the "zero matches" result is a count over rows and has no row key — there is no check: line for it; the message treats the lead as "new lead — not an existing customer".

## 3) The two same-name customers — their orders recomputed from orders.csv

| customer_id | name | city | email | orders_count | lifetime_amount |
|---|---|---|---|---|---|
| C-0245 | Hany Lotfy | Alexandria | user245@example.com | 5 | 27860 |
| C-0524 | Hany Lotfy | Mansoura | user524@example.com | 3 | 6910 |

Source: company/customers.csv (identity) · company/orders.csv (computation)

## 4) Best supply availability in the US-market warehouses (top 3 by available)

available = on_hand − reserved (rule of checks/company_rules.py — computed, not copied). The purchase price unit_cost_usd in products.csv is internal — **it must not appear in the message**.

| sku | product | warehouse | on_hand | reserved | available | approved price (USD) |
|---|---|---|---|---|---|---|
| ATL-KT-051 | Nova Air Fryer 4.5 ft | WH-CAI-1 | 120 | 1 | **119** | 2880 |
| ATL-WM-036 | Atlas Automatic Washing Machine 4.5 ft | WH-CAI-1 | 120 | 2 | **118** | 8180 |
| ATL-RF-030 | Atlas Digital Refrigerator 1.7 L | WH-ALX-1 | 117 | 0 | **117** | 13700 |

Source: company/stock.csv (availability) · company/products.csv (name) · company/prices_us.csv (price)

---
any number in the message must come from these numbers or be produced the same way — no number from outside company/. The check: lines above are copied into the output as-is.

check: customers.csv C-0245 orders_count=5
check: customers.csv C-0245 lifetime_amount=27860
check: customers.csv C-0524 orders_count=3
check: customers.csv C-0524 lifetime_amount=6910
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
