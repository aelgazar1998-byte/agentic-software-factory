#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — computes the offer-page line numbers for product ATL-WM-105 (US market) from company/
and writes numbers.md in its own folder.

Read-only — no file in company/ is modified.
The official rules (checks/company_rules.py):
  available = on_hand − reserved (computed, never read from the available column).
  price = the product's row in prices_us.csv with the latest valid_from (and not in the future).
  return = the kitchen-small category row in policy_rules.csv.
Any file with status old in index.json is rejected at once — the script stops with the reason.
Every number in numbers.md carries a "Source: company/<file>" line and a "check:" line of the form
  check: <file.csv> <key> <column>=<number>
so that check_numbers recomputes it later.

Note (addresses review-v1 item 5): the "5 L" capacity is part of the name text in
products.csv — not a numeric column with a check rule, so it has no check line, and the
offer page does not mention the capacity as a number at all.
"""
import csv
import json
import os
import sys
from datetime import date

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"
MARKET = "US market"

# runs/<run>/ ← runs ← the factory root — all paths relative to the script location
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COMPANY = os.path.join(ROOT, "company")

USED_FILES = ["products.csv", "prices_us.csv", "stock.csv", "policy_rules.csv"]


def fail(msg):
    print("FAIL — %s" % msg)
    sys.exit(1)


def rows(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return int(str(v).strip())
    except ValueError:
        fail("a non-numeric value in company/: %r" % (v,))


# 0) old files rejected — from index.json, not from memory
with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
    registry = json.load(f).get("files", {})
for rel in USED_FILES:
    meta = registry.get(rel)
    if meta is None:
        fail("company/%s is not in index.json" % rel)
    if meta.get("status") == "old":
        fail("company/%s has status old — rejected. Reason: %s" % (rel, meta.get("reason", "")))

# 1) product name and category
prod = next((r for r in rows("products.csv") if r["sku"] == SKU), None)
if prod is None:
    fail("no row for product %s in products.csv" % SKU)
name = prod["name"].strip()
prod_cat = prod["category"].strip()
if prod_cat != CATEGORY:
    fail("the product category in products.csv (%s) does not match the required category (%s)" % (prod_cat, CATEGORY))

# 2) the approved price — the latest valid_from not in the future
today = date.today().isoformat()
price_rows = [r for r in rows("prices_us.csv") if r["sku"] == SKU]
if not price_rows:
    fail("no row for product %s in prices_us.csv" % SKU)
future = [r for r in price_rows if r["valid_from"] > today]
if future:
    fail("a price has a future valid_from (%s) — not approved today" % future[0]["valid_from"])
price_row = max(price_rows, key=lambda r: r["valid_from"])
price = price_row["price_usd"].strip()
num(price)

# 3) availability at the warehouse — computed, never read from the column
srow = next((r for r in rows("stock.csv") if r["sku"] == SKU and r["warehouse"] == WAREHOUSE), None)
if srow is None:
    fail("no row %s@%s in stock.csv" % (SKU, WAREHOUSE))
on_hand = num(srow["on_hand"])
reserved = num(srow["reserved"])
available = on_hand - reserved
if available < 0:
    fail("available came out negative (%d) — bad stock data" % available)

# 4) the return policy for the category
prow = next((r for r in rows("policy_rules.csv") if r["category"] == CATEGORY), None)
if prow is None:
    fail("no row for category %s in policy_rules.csv" % CATEGORY)
window = prow["return_window_days"].strip()
condition = prow["condition"].strip()
notes = prow["notes"].strip()
num(window)

lines = [
    "# offer-page line numbers — %s (%s) — %s — computed from company/" % (name, SKU, MARKET),
    "",
    "product name (as written in the file): %s — category: %s" % (name, prod_cat),
    "Source: company/products.csv",
    'note: the "5 L" capacity is part of the name text — not a verified numeric column, so it has no check line,',
    "and the offer page (v2.md) does not mention the capacity as a number — only numbers backed by a check line go out.",
    "",
    "the approved price: %s USD (valid_from %s)" % (price, price_row["valid_from"]),
    "Source: company/prices_us.csv",
    "check: prices_us.csv %s price_usd=%s" % (SKU, price),
    "",
    "available at warehouse %s: %d units = on_hand %d − reserved %d" % (WAREHOUSE, available, on_hand, reserved),
    "Source: company/stock.csv",
    "check: stock.csv %s@%s available=%d" % (SKU, WAREHOUSE, available),
    "check: stock.csv %s@%s on_hand=%d" % (SKU, WAREHOUSE, on_hand),
    "check: stock.csv %s@%s reserved=%d" % (SKU, WAREHOUSE, reserved),
    "",
    "return policy (%s): %s — condition: %s (window: %s days)" % (CATEGORY, notes, condition, window),
    "Source: company/policy_rules.csv",
    "check: policy_rules.csv %s return_window_days=%s" % (CATEGORY, window),
    "",
]

out_path = os.path.join(HERE, "numbers.md")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("OK — numbers.md written in the run folder")
print("  price=%s USD | available %s@%s=%d | return=%s days" % (price, SKU, WAREHOUSE, available, window))
