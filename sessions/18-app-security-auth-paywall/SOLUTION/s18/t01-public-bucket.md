# t01 — what a public bucket would leak

## Script output

```
$ python3 audit_t01.py   (run from the repo root, reads company/ read-only)

index.json files: 24
files with status=old: 3
  old: prices/prices_us_2026-05.csv
  old: pages/offer-fryer-2026-10.md
  old: support/claim-cl-0914.md
products.csv rows: 401 | internal column: unit_cost_usd
staff.csv rows: 120
customers.csv rows: 1800 | PII columns: name + email
```

## The two columns

| Public-safe (a customer may see) | Internal-only (never in a public bucket) |
|---|---|
| `prices_us.csv`, `prices_uk.csv` (the approved lists) | `products.csv` — 401 rows, each with `unit_cost_usd` (margins) |
| `pages/offer-fryer-2026-11.md` (the live offer page) | `staff.csv` — 120 employees with names, ids, managers |
| `tone.md`, `policy_rules.csv` (return windows) | `customers.csv` — 1800 customers with name + email |
| | anything with status=old (3 files) — refused even inside the factory |

## The two sentences

If `company/` became a public bucket, the first leak would be the 1800 customer
emails and names, then every one of the 401 unit costs — the margin of the whole
business, in one directory listing.

The control that already behaves like a locked bucket is the company door
(`mcp/company_door.py`): it refuses old-status files and any path outside
`company/` in code, not by instruction — a bucket policy with default deny.
