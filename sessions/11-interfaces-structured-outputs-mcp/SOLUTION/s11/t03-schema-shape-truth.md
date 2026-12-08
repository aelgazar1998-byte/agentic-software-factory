# Mission 3 — the schema guarantees the shape, not the truth

## 1. The schema, in the strict subset style

`tools/check_orders.py` enforces, in code, the rules the talks teach: all 14 fields required, `additionalProperties: false` in effect, `currency` an enum with the single value USD, qty an int >= 1, unit_price a number, date in YYYY-MM-DD.

## 2. On the real file

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/check_orders.py company/orders.csv 100
```

```
rows validated=100 violations=0
schema: keys=14 required=all14 additionalProperties=false currency_enum=[USD]
```

The first 100 real orders all match the schema.

## 3. The doctored copy: the shape passes, the truth does not

`s11/orders_doctored.csv` = rows 1-10 of `company/orders.csv` with one edit: order O-000005 had its unit_price changed to 999 (total_amount left at 2490 — exactly the kind of mismatch a schema cannot see).

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/check_orders.py s11/orders_doctored.csv 10
```

```
rows validated=10 violations=0
schema: keys=14 required=all14 additionalProperties=false currency_enum=[USD]
```

Zero violations. The record is perfectly shaped and financially wrong.

## 4. The truth check: the approved price

The current approved price of ATL-WM-105 in `company/prices_us.csv` is one line: `ATL-WM-105,2990,2026-11-01`. So the 999 order understates the sale by 2990 − 999 = **1991 USD per unit**. That number is invisible to the schema; it only appears when a rule compares the record against the price file — which is what the checks layer does (`checks/check_numbers.py` recomputes, `checks/check_old_refs.py` refuses old price lists).

## 5. Errors compound

The weekly-report-1 run has **12 deliveries** in its `log.jsonl` (12 lines, the scanner in mission 1 confirms: `files=1 total_lines=12`). If each delivery step is 99% reliable:

0.99^12 = **88.6%** — one wasted step in twelve and the whole chain fails ~11.4% of the time.

That is the real production argument for constraints: not one call's tidiness, but stopping error compounding across a 12-handoff workflow.

**The two sentences:** the schema guaranteed the shape (right keys, right types, the enum, no extras) and could not guarantee the truth (999 passed every rule); the truth is caught by a different layer in this repo — the `checks/` scripts that recompute numbers against the company files, the same split as the course: schema for parsing, checks + review for correctness.
