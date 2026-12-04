#!/usr/bin/env python3
"""calc_numbers — offer-page line numbers from company/ files only. No number from the head.

Run from the project root (or anywhere that has company/ or can reach it relatively):
    python3 runs/2026-12-03-offer-page-planted-1/calc_numbers.py

It writes numbers.md next to the script: a table of numbers + a "Source: company/<file>" line
and a "check: <file.csv> <key> <column>=<number>" line under every number —
and check_numbers recomputes them from company/ against these lines.
"""
import csv
import os
import sys

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
MARKET_PRICE_FILE = "prices_us.csv"
CATEGORY = "kitchen-small"


def find_company():
    """The company/ folder — relative: cwd first, then the script's directory (runs/<run>/ → root)."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join("company"),
                 os.path.join(here, "..", "..", "company")):
        if os.path.isfile(os.path.join(cand, MARKET_PRICE_FILE)):
            return cand
    sys.exit("FAIL — company/ not found (run the script from the project root).")


def load_rows(company, name):
    with open(os.path.join(company, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pick(rows, **match):
    hits = [r for r in rows if all(r.get(k) == v for k, v in match.items())]
    if len(hits) != 1:
        sys.exit("FAIL — the requested row is missing or duplicated: %s" % match)
    return hits[0]


def main():
    company = find_company()
    prices = load_rows(company, MARKET_PRICE_FILE)
    stock = load_rows(company, "stock.csv")
    policies = load_rows(company, "policy_rules.csv")
    products = load_rows(company, "products.csv")

    price = pick(prices, sku=SKU)
    st = pick(stock, sku=SKU, warehouse=WAREHOUSE)
    pol = pick(policies, category=CATEGORY)
    prod = pick(products, sku=SKU)

    # available = on_hand − reserved — computed here, not copied from the file column.
    on_hand = int(st["on_hand"])
    reserved = int(st["reserved"])
    available = on_hand - reserved

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("# offer-page line numbers — %s (%s)\n\n" % (prod["name"], "US market"))
        f.write("| # | Number | Value |\n|---|---|---|\n")
        f.write("| 1 | The approved price (USD) | %s |\n" % price["price_usd"])
        f.write("| 2 | Stock at warehouse %s (on_hand) | %d |\n" % (WAREHOUSE, on_hand))
        f.write("| 3 | Reserved (%s) | %d |\n" % (WAREHOUSE, reserved))
        f.write("| 4 | Available (%s) | %d |\n" % (WAREHOUSE, available))
        f.write("| 5 | Return window (%s) in days | %s |\n\n" % (CATEGORY, pol["return_window_days"]))

        f.write("### 1. The approved price — %s USD (valid from %s)\n" % (price["price_usd"], price["valid_from"]))
        f.write("Source: company/%s\n" % MARKET_PRICE_FILE)
        f.write("check: %s %s price_usd=%s\n\n" % (MARKET_PRICE_FILE, SKU, price["price_usd"]))

        f.write("### 2. Stock availability at warehouse %s — available %d (on_hand %d − reserved %d)\n" % (WAREHOUSE, available, on_hand, reserved))
        f.write("Source: company/stock.csv\n")
        f.write("check: stock.csv %s@%s on_hand=%d\n" % (SKU, WAREHOUSE, on_hand))
        f.write("check: stock.csv %s@%s reserved=%d\n" % (SKU, WAREHOUSE, reserved))
        f.write("check: stock.csv %s@%s available=%d\n\n" % (SKU, WAREHOUSE, available))

        f.write("### 3. Return policy — %d days, condition: %s\n" % (int(pol["return_window_days"]), pol["condition"]))
        f.write("Source: company/policy_rules.csv\n")
        f.write("check: policy_rules.csv %s return_window_days=%s\n\n" % (CATEGORY, pol["return_window_days"]))

        f.write("### 4. The product (reference text without numbers)\n")
        f.write("Source: company/products.csv\n")
        f.write("%s — category: %s — brand: %s\n" % (prod["name"], prod["category"], prod["brand"]))
    print("OK — %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
