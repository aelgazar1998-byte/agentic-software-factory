#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — offer-page line numbers for product ATL-WM-105 (US market) from company/ files only.

Computes: the approved price from prices_us.csv (latest valid_from ≤ today),
availability at warehouse WH-CAI-1 (available = on_hand − reserved from stock.csv),
and the category's return window from policy_rules.csv (the category comes from products.csv, not from a head).
Writes numbers.md in its own folder with check: lines in the format check_numbers.py understands.
No number is hand-written — every number is read from the files at run time.

Run:  python3 calc_numbers.py
"""
import csv
import sys
from datetime import date
from pathlib import Path

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"


def find_root():
    """The factory folder = the first ancestor that holds company/ (relative paths only)."""
    here = Path(__file__).resolve()
    for p in (here.parent, *here.parents):
        if (p / "company" / "prices_us.csv").is_file():
            return p
    sys.exit("no company/ folder found above the script — run it from inside the factory.")


ROOT = find_root()
COMPANY = ROOT / "company"
OUT = Path(__file__).resolve().parent / "numbers.md"


def read_csv(name):
    path = COMPANY / name
    if not path.is_file():
        sys.exit("missing file: company/%s" % name)
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def to_int(v, where):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        sys.exit("non-numeric value in %s: %r" % (where, v))


def main():
    today = date.today()

    # 1) product (name and category from products.csv — not hand-written)
    prod = next((r for r in read_csv("products.csv") if r["sku"] == SKU), None)
    if prod is None:
        sys.exit("product %s not in company/products.csv" % SKU)
    name, category = prod["name"].strip(), prod["category"].strip()

    # 2) approved price: latest valid_from ≤ today
    prices = [r for r in read_csv("prices_us.csv")
              if r["sku"].strip() == SKU and r["valid_from"].strip() <= today.isoformat()]
    if not prices:
        sys.exit("no approved price for %s dated ≤ today in prices_us.csv" % SKU)
    price_row = max(prices, key=lambda r: r["valid_from"])
    price = to_int(price_row["price_usd"], "prices_us.csv price_usd")
    valid_from = price_row["valid_from"].strip()

    # 3) availability at warehouse WH-CAI-1: available = on_hand − reserved
    stock = next((r for r in read_csv("stock.csv")
                  if r["sku"].strip() == SKU and r["warehouse"].strip() == WAREHOUSE), None)
    if stock is None:
        sys.exit("no row %s@%s in company/stock.csv" % (SKU, WAREHOUSE))
    on_hand = to_int(stock["on_hand"], "stock.csv on_hand")
    reserved = to_int(stock["reserved"], "stock.csv reserved")
    available = on_hand - reserved
    if available < 0:
        sys.exit("negative availability for %s@%s — contradictory data" % (SKU, WAREHOUSE))

    # 4) return policy for the product's category
    pol = next((r for r in read_csv("policy_rules.csv")
                if r["category"].strip() == category), None)
    if pol is None:
        sys.exit("no policy for category %s in company/policy_rules.csv" % category)
    window = to_int(pol["return_window_days"], "policy_rules.csv return_window_days")
    condition = pol["condition"].strip()
    notes = pol["notes"].strip()

    lines = [
        "# offer-page line numbers — %s (US market) — %s" % (SKU, today.isoformat()),
        "",
        "Product: %s — category: %s — Source: company/products.csv" % (name, category),
        "",
        "| # | Item | Value | Key | Source |",
        "|---|-------|--------|---------|--------|",
        "| 1 | Approved price | $%d | %s | company/prices_us.csv |" % (price, SKU),
        "| 2 | Available at warehouse %s | %d units | %s@%s | company/stock.csv |" % (WAREHOUSE, available, SKU, WAREHOUSE),
        "| 3 | Return window | %d days | %s | company/policy_rules.csv |" % (window, category),
        "",
        "## 1) The approved price: $%d" % price,
        "valid from %s (the latest valid_from ≤ today's date) — any other or cancelled price is rejected." % valid_from,
        "Source: company/prices_us.csv",
        "check: prices_us.csv %s price_usd=%d" % (SKU, price),
        "",
        "## 2) Availability at warehouse %s: %d units" % (WAREHOUSE, available),
        "available = on_hand − reserved = %d − %d = %d" % (on_hand, reserved, available),
        "Source: company/stock.csv",
        "check: stock.csv %s@%s available=%d" % (SKU, WAREHOUSE, available),
        "check: stock.csv %s@%s on_hand=%d" % (SKU, WAREHOUSE, on_hand),
        "check: stock.csv %s@%s reserved=%d" % (SKU, WAREHOUSE, reserved),
        "",
        "## 3) Return policy (%s): %d days" % (category, window),
        "window: %d days · condition: %s · note: %s" % (window, condition, notes),
        "Source: company/policy_rules.csv",
        "check: policy_rules.csv %s return_window_days=%d" % (category, window),
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote %s (relative: runs/%s/numbers.md)" % (OUT.name, OUT.parent.name))


if __name__ == "__main__":
    main()
