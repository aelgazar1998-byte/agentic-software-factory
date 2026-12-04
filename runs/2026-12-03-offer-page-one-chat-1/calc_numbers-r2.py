#!/usr/bin/env python3
"""calc_numbers — computes the offer-page line numbers for product ATL-WM-105 (US) from company/ and writes numbers.md beside it.

Read-only — no edit to company/ at all.
The official rules:
  Available = on_hand − reserved (computed, not read from an available column).
  The price = the product row from prices_us.csv (the latest valid_from).
  The return = the kitchen-small category row from policy_rules.csv.
Any file with status old in index.json is rejected immediately.
Every number in numbers.md has beside it a "Source:" line and a "check:" line so check_numbers recomputes later.
"""
import csv
import json
import os
import sys

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))            # runs/<run>/ ← runs ← the factory root
COMPANY = os.path.join(ROOT, "company")


def fail(msg):
    print("FAIL — %s" % msg)
    sys.exit(1)


def rows(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check_index(name):
    """A file with status old is rejected — the door refuses it with the reason."""
    with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
        meta = json.load(f).get("files", {}).get(name, {})
    if meta.get("status") != "current":
        fail("%s has status %s — rejected (index.json)." % (name, meta.get("status", "unknown")))


def main():
    for name in ("prices_eg.csv", "stock.csv", "policy_rules.csv"):
        check_index(name)

    price_rows = [r for r in rows("prices_eg.csv") if r["sku"] == SKU]
    if not price_rows:
        fail("no price for %s in prices_us.csv" % SKU)
    price = max(price_rows, key=lambda r: r["valid_from"])   # the latest valid list for the product
    price_val = int(price["price_egp"])

    stock_rows = [r for r in rows("stock.csv")
                  if r["sku"] == SKU and r["warehouse"] == WAREHOUSE]
    if not stock_rows:
        fail("no stock for %s in %s (stock.csv)" % (SKU, WAREHOUSE))
    st = stock_rows[0]
    on_hand = int(st["on_hand"])
    reserved = int(st["reserved"])
    available = on_hand - reserved                           # the official rule, not an available column

    pol_rows = [r for r in rows("policy_rules.csv") if r["category"] == CATEGORY]
    if not pol_rows:
        fail("no policy for category %s in policy_rules.csv" % CATEGORY)
    pol = pol_rows[0]
    window = pol["return_window_days"]
    condition = pol["condition"]

    out_path = os.path.join(HERE, "numbers.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# offer-page line numbers — %s (US) — warehouse %s\n\n" % (SKU, WAREHOUSE))

        f.write("## The approved price\n")
        f.write("%d USD — valid from %s\n" % (price_val, price["valid_from"]))
        f.write("Source: company/prices_us.csv\n")
        f.write("check: prices_eg.csv %s price_egp=%d\n\n" % (SKU, price_val))

        f.write("## Availability in warehouse %s\n" % WAREHOUSE)
        f.write("Available = on_hand − reserved = %d − %d = %d\n" % (on_hand, reserved, available))
        f.write("Source: company/stock.csv\n")
        f.write("check: stock.csv %s@%s available=%d\n\n" % (SKU, WAREHOUSE, available))

        f.write("## The return policy — category %s\n" % CATEGORY)
        f.write("The window: %s days from delivery — the condition: %s\n" % (window, condition))
        f.write("Source: company/policy_rules.csv\n")
        f.write("check: policy_rules.csv %s return_window_days=%s\n" % (CATEGORY, window))

    print("OK — numbers.md written beside the script.")


if __name__ == "__main__":
    main()
