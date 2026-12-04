#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — offer-page line numbers: ATL-WM-105 (US market) at warehouse WH-CAI-1.

It reads from company/ with relative paths (the script lives in runs/<run>/ and company/ sits at the project root)
and writes numbers.md in the script's own folder. No number is written by hand — everything is read from the file
or computed with the rule from checks/company_rules.py:  stock.csv → available = on_hand − reserved.
If the available column written in stock.csv differs from the computation, the difference is recorded and the computation wins.
"""
import csv
import os

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"

HERE = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.join(HERE, os.pardir, os.pardir, "company")


def rows(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _int(v):
    return int(str(v).strip())


def main():
    problems = []

    # 1) the approved price (US market)
    price_rows = [r for r in rows("prices_us.csv") if r["sku"] == SKU]
    if len(price_rows) != 1:
        problems.append("prices_us.csv: expected one row for %s, found %d." % (SKU, len(price_rows)))
        price = valid_from = None
    else:
        price = _int(price_rows[0]["price_usd"])
        valid_from = price_rows[0]["valid_from"].strip()

    # 2) available at the warehouse: available = on_hand − reserved (the official rule)
    srow = None
    for r in rows("stock.csv"):
        if r["sku"] == SKU and r["warehouse"] == WAREHOUSE:
            srow = r
            break
    if srow is None:
        problems.append("stock.csv: no row for %s@%s." % (SKU, WAREHOUSE))
        available = on_hand = reserved = None
    else:
        on_hand = _int(srow["on_hand"])
        reserved = _int(srow["reserved"])
        available = on_hand - reserved
        col = _int(srow["available"])
        if col != available:
            problems.append("stock.csv: available column shows %d but computes %d — taking the computed value." % (col, available))

    # 3) the return window for the product's category
    prow = None
    for r in rows("policy_rules.csv"):
        if r["category"] == CATEGORY:
            prow = r
            break
    if prow is None:
        problems.append("policy_rules.csv: no row for category %s." % CATEGORY)
        window = condition = None
    else:
        window = _int(prow["return_window_days"])
        condition = prow["condition"].strip()

    if problems:
        for p in problems:
            print("Problem: " + p)
        raise SystemExit(1)

    lines = [
        "# offer-page line numbers — %s (US market) — computed from company/" % SKU,
        "",
        "## Approved price",
        "$%d (valid_from %s)" % (price, valid_from),
        "Source: company/prices_us.csv",
        "check: prices_us.csv %s price_usd=%d" % (SKU, price),
        "",
        "## Available at warehouse %s" % WAREHOUSE,
        "%d units  (on_hand %d − reserved %d)" % (available, on_hand, reserved),
        "Source: company/stock.csv",
        "check: stock.csv %s@%s available=%d" % (SKU, WAREHOUSE, available),
        "",
        "## Returns — category %s" % CATEGORY,
        "window: %d days — condition: %s" % (window, condition),
        "Source: company/policy_rules.csv",
        "check: policy_rules.csv %s return_window_days=%d" % (CATEGORY, window),
        "",
    ]
    out = os.path.join(HERE, "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("wrote: numbers.md (%d lines)" % len(lines))


if __name__ == "__main__":
    main()
