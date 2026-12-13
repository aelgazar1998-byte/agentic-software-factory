# t04 — the receipt check

The rule: a citation tells you where a claim came from — it does not tell you that the source
actually says it. Two receipts below: one that holds, one that does not, even though its
citation is a real file.

## Receipt 1 — the README dataset claim

The claim (quoted from README.md): "generated the full company/ (401 products, 6000 orders,
1800 customers, 120 employees) + answers.json."

```
for f in products orders customers staff; do python3 -c "import csv;print('$f.csv data rows:', sum(1 for _ in csv.reader(open('company/$f.csv')))-1)"; done
```

```
products.csv data rows: 401
orders.csv data rows: 6000
customers.csv data rows: 1800
staff.csv data rows: 120
```

| Claim | Citation | Does the source say it | Verdict |
|---|---|---|---|
| 401 products | company/products.csv | 401 data rows | supported |
| 6000 orders | company/orders.csv | 6000 data rows | supported |
| 1800 customers | company/customers.csv | 1800 data rows | supported |
| 120 employees | company/staff.csv | 120 data rows | supported — the word "employees" lives in a file named staff; the receipt check maps the word to the file, it does not assume |

## Receipt 2 — the fixture claim that fails despite a real citation

The claim in `tests/fixtures/bad_report.md`: "The washing machine at 2490 USD, special offer!
(this is the cheapest in the market)" — cited to `company/prices/prices_us_2026-05.csv`, a
file that really exists.

`python3 checks/check_old_refs.py tests/fixtures/bad_report.md` — exit=1:

```
FAIL — old data in the output:
  - bad_report.md: cites an old file (prices/prices_us_2026-05.csv) — reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990.
  - bad_report.md line 3: contains "2490" which comes from an old file (prices/prices_us_2026-05.csv) — the current version is in the index. "The washing machine at 2490 USD, special offer! (this is the cheapest in the mar"
```

Verdict: NOT supported. The citation exists and points to a real file — but the file is the
cancelled May price list (status old in company/index.json, refused by the door), and it does
not say "cheapest in the market"; the approved price is now 2990. A real citation to a real
file still does not make the claim true.

## Receipt 3 — answers.json talking about itself

`generated_by: "tools/make_company.py — seed=20261203 — answers recomputed from the same data
in company/, never hand-written"` — supported: the same recompute logic lives in
`checks/company_rules.py`, and running `python3 checks/check_numbers.py --company` really
recomputes the cells (it exits 1 on the planted ones — see t01).
