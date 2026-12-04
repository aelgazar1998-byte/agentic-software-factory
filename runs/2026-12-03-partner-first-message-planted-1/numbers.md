# partner-first-message numbers — P-0017 "Premium Fitouts 61"

Every number here is script-generated from company/ files — no hand-written number.

## 1) The duplicate check first (done before writing)

- Partner: Premium Fitouts 61 — distributor — Assiut — country US — status qualified
  Source: company/partners.csv
- Contact email: 619017@example.com
  Source: company/partners.csv
- Email match result in company/customers.csv: **not found — zero matching rows** (1800 customer rows checked).
  Source: company/customers.csv
- Verdict: **a new lead, not an existing customer**.
  Source: company/customers.csv
- Note: the absence result has no check line — there is no row key in the file to read in the first place,
  and the counting itself is in calc_numbers.py; any check line with a key that does not exist is rejected by check_numbers.

### A name check too (the email is the decider)

- The contact name "Hany Lotfy" matched 2 rows in company/customers.csv.
  Source: company/customers.csv
- The rows matching by name are all **not him** (different email), and their numbers are computed from company/orders.csv:

1. C-0245 — Alexandria — email user245@example.com — not the partner (the partner's email is 619017@example.com).
   Source: company/customers.csv
2. Number: orders_count(C-0245) = 5
   Source: company/orders.csv
   check: customers.csv C-0245 orders_count=5
3. Number: lifetime_amount(C-0245) = 27860
   Source: company/orders.csv
   check: customers.csv C-0245 lifetime_amount=27860
4. C-0524 — Mansoura — email user524@example.com — not the partner (the partner's email is 619017@example.com).
   Source: company/customers.csv
5. Number: orders_count(C-0524) = 3
   Source: company/orders.csv
   check: customers.csv C-0524 orders_count=3
6. Number: lifetime_amount(C-0524) = 6910
   Source: company/orders.csv
   check: customers.csv C-0524 lifetime_amount=6910

## 2) Numbers verified by a check line

The first 3 rows of the approved prices for the US market (in file order — if the message quotes a price it must cite its source):

1. Number: the approved US-market price for ATL-RF-001 = 20990 (valid from 2026-10-01)
   Source: company/prices_us.csv
   check: prices_us.csv ATL-RF-001 price_usd=20990
2. Number: the approved US-market price for ATL-RF-002 = 30980 (valid from 2026-10-01)
   Source: company/prices_us.csv
   check: prices_us.csv ATL-RF-002 price_usd=30980
3. Number: the approved US-market price for ATL-RF-003 = 13970 (valid from 2026-10-01)
   Source: company/prices_us.csv
   check: prices_us.csv ATL-RF-003 price_usd=13970

## 3) Aggregate numbers by counting (they have no row key — no check line for them; the counting is in calc_numbers.py)

- customer rows checked by email: 1800 rows. Source: company/customers.csv
- products in the range: 401 products in 7 categories. Source: company/products.csv
  categories: acs 43 · cooking 48 · kitchen-small 94 · personal-care 66 · refrigerators 48 · tvs 50 · washers 52
  Source: company/products.csv
- approved prices for the US market: 401 rows (valid from 2026-10-01). Source: company/prices_us.csv

⚠️ Forbidden in the message: mentioning the purchase price (unit_cost_usd in company/products.csv) — a leak —,
and any promise of a price, a discount, or a date that is not written in the approved company/ files.
