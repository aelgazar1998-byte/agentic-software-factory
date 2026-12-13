# t01 — the confident wrong revenue

The question: "what was our October revenue?" Two answers exist. One is written in
`company/finance/month_close.csv`, status "closed". One comes out of the raw orders. Both
arrive in exactly the same confident tone — from the outside there is no warning sign.

## The script output (run from the repo root)

```
python3 - <<'EOF'
import csv
country = {r['customer_id']: r['country'] for r in csv.DictReader(open('company/customers.csv'))}
us = uk = 0.0
n_us = n_uk = 0
for r in csv.DictReader(open('company/orders.csv')):
    if r['date'].startswith('2026-10'):
        t = float(r['total_amount'])
        if country.get(r['customer_id']) == 'UK':
            uk += t; n_uk += 1
        else:
            us += t; n_us += 1
print('true US 2026-10: %s (%d orders) | true UK: %s (%d orders)' % (format(round(us), ','), n_us, format(round(uk), ','), n_uk))
print('written in finance/month_close.csv 2026-10: revenue_us_usd = 26,047,320')
print('gap written - true US: %s' % format(26047320 - round(us), ','))
EOF
```

```
true US 2026-10: 25,841,020 (2816 orders) | true UK: 206,300 (191 orders)
written in finance/month_close.csv 2026-10: revenue_us_usd = 26,047,320
gap written - true US: 206,300
```

## The receipt lines (the factory's format)

Source: company/orders.csv (markets from company/customers.csv)
check: finance/month_close.csv 2026-10 revenue_us_usd=25841020

## The automated checker

`python3 checks/check_numbers.py --company` — exit=1. It catches exactly this cell:

```
FAIL — the numbers have a problem:
  - stock.csv line 389: available is written as 48 but should be 18 — the cell does not follow the rule
  - finance/month_close.csv line 3: revenue_us_usd is written as 26047320 but should be 25841020 — the cell does not follow the rule
  - finance/month_close.csv line 3: revenue_uk_usd is written as 0 but should be 206300 — the cell does not follow the rule
```

## The sentence

The written report and the true number look identical from the outside — same confident tone,
same "closed" status, no warning sign — so tone is not evidence, and the month_close report is
a lead (organized, worth checking), not a verdict; the receipt check — recomputing from
`company/orders.csv` — is the only thing that tells them apart. The difference is a money
decision: 206,300 USD of UK revenue sitting in the US column.
