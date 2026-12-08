#!/usr/bin/env python3
"""Practice tool for session 11, mission 3 — validate order records against a
strict schema, written in the subset style the talks teach:

    - every field required (an "optional" field is made nullable, not absent)
    - additionalProperties: false in effect (any extra key is a violation)
    - currency is an enum with one value: USD
    - qty is an int >= 1, unit_price a number, date is YYYY-MM-DD

PRACTICE TOOL - invented for training (session 11 of the Atlas Home course).
The schema rules are code here (stdlib only) the way a strict validator would
enforce them after generation.

Usage:
    python3 sessions/11-interfaces-structured-outputs-mcp/tools/check_orders.py <csv-path> [limit]

Examples:
    python3 .../check_orders.py company/orders.csv 100        # first 100 real orders
    python3 .../check_orders.py SOLUTION/s11/orders_doctored.csv 10
"""
import csv
import re
import sys

KEYS = ["order_id", "date", "customer_id", "sku", "qty", "unit_price", "currency",
        "warehouse", "status", "campaign_id", "shipping_fee", "delivery_date",
        "total_amount", "order_time"]


def validate(rec):
    errs = []
    missing = [k for k in KEYS if k not in rec or rec[k] is None]
    if missing:
        errs.append("missing required: " + ",".join(missing))
    extra = [k for k in rec if k not in KEYS]
    if extra:
        errs.append("additionalProperties: " + ",".join(extra))
    if rec.get("currency") != "USD":
        errs.append("currency not in enum [USD]: %r" % rec.get("currency"))
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", rec.get("date") or ""):
        errs.append("date not YYYY-MM-DD")
    try:
        if int(rec.get("qty") or 0) < 1:
            errs.append("qty < 1")
    except ValueError:
        errs.append("qty not an int")
    try:
        float(rec.get("unit_price") or "")
    except ValueError:
        errs.append("unit_price not a number")
    return errs


def main():
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    n = bad = 0
    with open(path, encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if i >= limit:
                break
            n += 1
            errs = validate(row)
            if errs:
                bad += 1
                print("%s: %s" % (row.get("order_id", "?"), "; ".join(errs)))
    print("rows validated=%d violations=%d" % (n, bad))
    print("schema: keys=%d required=all%d additionalProperties=false currency_enum=[USD]"
          % (len(KEYS), len(KEYS)))


if __name__ == "__main__":
    main()
