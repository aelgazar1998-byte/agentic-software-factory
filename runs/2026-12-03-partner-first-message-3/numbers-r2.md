# partner-first-message line numbers — P-0017 "Premium Fitouts 61"

A fictional company for training. Every number below is derived from company/ files by direct reading — no number is written without a source and a check line.

## 1) Duplicate check result (run before writing)

**Result: a new lead, not an existing customer.**
The partner email 619017@example.com is not in company/customers.csv — no identity match.

⚠️ Name similarity (not an identity match): the name "Hany Lotfy" exists as other customers' name, but their city and emails differ from the partner (Assiut, 619017@example.com) — not the same person:
- C-0245 · Alexandria · user245@example.com
- C-0524 · Mansoura · user524@example.com
Required from the writer: never use these customers' numbers — they are other people, and the message is written as a first contact with this partner.

Source: company/customers.csv
Source: company/partners.csv
check: customers.csv 619017@example.com not_found → new lead (email check)

## 2) Partner data (text facts — not numbers)

| Item | Value | Source |
|---|---|---|
| Partner ID | P-0017 | company/partners.csv |
| Company name | Premium Fitouts 61 | company/partners.csv |
| Type | distributor | company/partners.csv |
| City | Assiut | company/partners.csv |
| Country | US | company/partners.csv |
| Contact name | Hany Lotfy | company/partners.csv |
| Contact email | 619017@example.com | company/partners.csv |
| Status | qualified | company/partners.csv |
| Notes | — | company/partners.csv |

## 3) Verified numbers table — approved US market prices

Approved selling prices for the US market (the live list — not an old cancelled list). Under every number: a source line and a check line.

| # | Item | Value |
|---|---|---|
| 1 | Phoenix Cassette Air Conditioner 1200 W (ATL-AC-001 — acs) | $14550 |
| 2 | Nova Air Fryer 5.5 L (ATL-AC-030 — kitchen-small) | $950 |
| 3 | Atlas Gas Oven 5-burner 6 L (ATL-CK-001 — cooking) | $8860 |
| 4 | Atlas Pro Hair Dryer 6 L (ATL-PC-001 — personal-care) | $680 |
| 5 | Atlas Digital Refrigerator 4.5 ft (ATL-RF-001 — refrigerators) | $20990 |
| 6 | Phoenix Android TV 32 inch (ATL-TV-001 — tvs) | $13080 |
| 7 | Atlas Automatic Washing Machine 6 L (ATL-WM-001 — washers) | $8760 |
| 8 | Atlas Digital Air Fryer 5 L (ATL-WM-105 — kitchen-small) | $2990 |

Source and check lines — in the same order as the table:

1) ATL-AC-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $14550
Source: company/prices_us.csv
check: prices_us.csv ATL-AC-001 price_usd=14550

2) ATL-AC-030 — approved selling price in the US market (valid from 2026-10-01):
Value: $950
Source: company/prices_us.csv
check: prices_us.csv ATL-AC-030 price_usd=950

3) ATL-CK-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $8860
Source: company/prices_us.csv
check: prices_us.csv ATL-CK-001 price_usd=8860

4) ATL-PC-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $680
Source: company/prices_us.csv
check: prices_us.csv ATL-PC-001 price_usd=680

5) ATL-RF-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $20990
Source: company/prices_us.csv
check: prices_us.csv ATL-RF-001 price_usd=20990

6) ATL-TV-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $13080
Source: company/prices_us.csv
check: prices_us.csv ATL-TV-001 price_usd=13080

7) ATL-WM-001 — approved selling price in the US market (valid from 2026-10-01):
Value: $8760
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-001 price_usd=8760

8) ATL-WM-105 — approved selling price in the US market (valid from 2026-11-01):
Value: $2990
Source: company/prices_us.csv
check: prices_us.csv ATL-WM-105 price_usd=2990

## 4) Notes for the writer (so it does not fail another check)

- every number written in v1.md must carry its check line from the table above — the previous v1 was rejected because it had no check line at all.
- selling prices come from prices_us.csv only. The purchase cost (unit_cost_usd in products.csv) is an internal secret — never mention it or hint at it in the message.
- no aggregated numbers (product count, customer count, total sales) — they cannot be verified by a check line on a single row, so the message goes out without them.
- no price from any list or page whose status is old in company/index.json — the approved list for the US market is prices_us.csv only.
- tone: company/tone.md — respectful, direct plain English.
