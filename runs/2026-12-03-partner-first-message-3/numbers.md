# partner-first-message line numbers — P-0017 "Premium Fitouts 61"

Computed by calc_numbers.py from company/ files — no number written by hand. The check lines are read again by checks/check_numbers.py.

## 1) Duplicate check — run before writing

The email 619017@example.com is **not present** in customers.csv → this lead is a **new lead**, not an existing customer.

Source: company/customers.csv

Result for the writer: the message is written as a **first contact** — not as an existing customer, and no orders number is mentioned in the message.

Name match: there are customers with the same name but **not the same person** — the email and the city differ from the lead:

| Customer | Name | City | Email | Orders | Total purchases |
|---|---|---|---|---|---|
| C-0245 | Hany Lotfy | Alexandria | user245@example.com | 5 | 27860 |
| C-0524 | Hany Lotfy | Mansoura | user524@example.com | 3 | 6910 |

Source: company/customers.csv
check: customers.csv C-0245 orders_count=5
Source: company/orders.csv
check: customers.csv C-0245 lifetime_amount=27860
Source: company/customers.csv
check: customers.csv C-0524 orders_count=3
Source: company/orders.csv
check: customers.csv C-0524 lifetime_amount=6910

(The numbers in this table prove the similarity is name-only — **do not use them in the message**, because this lead is not this customer.)

## 2) Lead data (partners.csv)

| Field | Value |
|---|---|
| Company | Premium Fitouts 61 |
| Type | distributor |
| City | Assiut |
| Country | US |
| Contact | Hany Lotfy |
| Email | 619017@example.com |
| Status | qualified |

Source: company/partners.csv

## 3) The lineup — samples at the approved US market prices

Lineup categories in products.csv: acs, cooking, kitchen-small, personal-care, refrigerators, tvs, washers.

Source: company/products.csv

| SKU | Product | Category | Brand | Approved US price (USD) | Valid from |
|---|---|---|---|---|---|
| ATL-RF-001 | Atlas Digital Refrigerator 4.5 ft | refrigerators | Nova | 20990 | 2026-10-01 |
| ATL-WM-001 | Atlas Automatic Washing Machine 6 L | washers | Oryx | 8760 | 2026-10-01 |
| ATL-AC-001 | Phoenix Cassette Air Conditioner 1200 W | acs | Oryx | 14550 | 2026-10-01 |
| ATL-TV-001 | Phoenix Android TV 32 inch | tvs | Ceramax | 13080 | 2026-10-01 |

Price proof (the approved US price is read again from prices_us.csv):

Source: company/products.csv
Source: company/prices_us.csv
check: prices_us.csv ATL-RF-001 price_usd=20990

Source: company/products.csv
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-001 price_usd=8760

Source: company/products.csv
Source: company/prices_us.csv
check: prices_us.csv ATL-AC-001 price_usd=14550

Source: company/products.csv
Source: company/prices_us.csv
check: prices_us.csv ATL-TV-001 price_usd=13080
Warning for the writer: purchase prices (the unit_cost_usd column in products.csv) **must not appear in the message** — only the approved prices in prices_us.csv are allowed.

Source: company/policies.md
