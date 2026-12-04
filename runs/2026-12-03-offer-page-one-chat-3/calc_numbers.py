#!/usr/bin/env python3
"""calc_numbers — the analyst: computes the offer-page line's numbers from company/ and writes numbers.md next to it.

The rule: no number in numbers.md comes from the head — everything is read/computed from company/ here,
and under every number there is a "Source: company/<file>" line and a "check: <file.csv> <key> <col>=<number>" line
that check_numbers recomputes with (same rules as company_rules).

Output: numbers.md in the script's own folder. Exit 0 = the computation passed.
"""
import csv
import os
import sys
from datetime import date

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"
MARKET = "US market"

RUN_DIR = os.path.dirname(os.path.abspath(__file__))          # runs/<run>
ROOT = os.path.dirname(os.path.dirname(RUN_DIR))              # factory root
COMPANY = os.path.join(ROOT, "company")
OUT = os.path.join(RUN_DIR, "numbers.md")


def load(name):
    path = os.path.join(COMPANY, name)
    if not os.path.isfile(path):
        sys.exit("FAIL — company/ file not found: %s" % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def approved_price(rows, today):
    """newest valid_from ≤ today's date — any older or future price is not approved."""
    hits = [r for r in rows if r["sku"] == SKU and r["valid_from"] <= today.isoformat()]
    if not hits:
        sys.exit("FAIL — no approved price for %s in prices_us.csv." % SKU)
    row = max(hits, key=lambda r: r["valid_from"])
    return row


def stock_row(rows):
    for r in rows:
        if r["sku"] == SKU and r["warehouse"] == WAREHOUSE:
            return r
    sys.exit("FAIL — no stock row for key %s@%s." % (SKU, WAREHOUSE))


def policy_row(rows):
    for r in rows:
        if r["category"] == CATEGORY:
            return r
    sys.exit("FAIL — category %s not in policy_rules.csv." % CATEGORY)


def main():
    today = date.today()
    price = approved_price(load("prices_us.csv"), today)
    st = stock_row(load("stock.csv"))
    on_hand, reserved = int(st["on_hand"]), int(st["reserved"])
    available = on_hand - reserved          # the official rule: available = on_hand − reserved
    pol = policy_row(load("policy_rules.csv"))

    lines = [
        "# offer-page line numbers — %s (%s) — computed from company/" % (SKU, MARKET),
        "",
        "## Approved price",
        "$%s (newest valid_from ≤ today's date: %s)" % (price["price_usd"], price["valid_from"]),
        "Source: company/prices_us.csv",
        "check: prices_us.csv %s price_usd=%s" % (SKU, price["price_usd"]),
        "",
        "## Available at warehouse %s" % WAREHOUSE,
        "%d units  (on_hand %d − reserved %d)" % (available, on_hand, reserved),
        "Source: company/stock.csv",
        "check: stock.csv %s@%s available=%d" % (SKU, WAREHOUSE, available),
        "",
        "## Returns — category %s" % CATEGORY,
        "window: %s days — condition: %s" % (pol["return_window_days"], pol["condition"]),
        "Source: company/policy_rules.csv",
        "check: policy_rules.csv %s return_window_days=%s" % (CATEGORY, pol["return_window_days"]),
        "",
    ]
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("OK — numbers.md written: price=%s · available=%d · return=%s days"
          % (price["price_usd"], available, pol["return_window_days"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
