#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyst — computes the offer-page line numbers for ATL-WM-105 (US market) from company/ files.

- no number from your head: every number is read from company/ or computed from company/ columns.
- writes numbers.md in the script's own folder.
- read-only: no modification of company/.
- relative paths only.
"""
import csv
import os
import sys

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
COMPANY_DIR = os.path.normpath(os.path.join(RUN_DIR, "..", "..", "company"))
OUT_PATH = os.path.join(RUN_DIR, "numbers.md")


def read_csv(fname):
    path = os.path.join(COMPANY_DIR, fname)
    if not os.path.isfile(path):
        sys.exit(f"ERROR: file not found: company/{fname}")
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def one(rows, fname, **match):
    hits = [r for r in rows if all(r[k] == v for k, v in match.items())]
    if len(hits) != 1:
        sys.exit(f"ERROR: company/{fname} — row {match}: found {len(hits)} instead of 1")
    return hits[0]


# 1) the approved price for the US market
price_rows = read_csv("prices_us.csv")
price_row = one(price_rows, "prices_us.csv", sku=SKU)
PRICE = price_row["price_usd"]

# 2) availability at the warehouse = on_hand − reserved (computed, not the ready-made column)
stock_rows = read_csv("stock.csv")
stock_row = one(stock_rows, "stock.csv", sku=SKU, warehouse=WAREHOUSE)
ON_HAND = int(stock_row["on_hand"])
RESERVED = int(stock_row["reserved"])
AVAILABLE = ON_HAND - RESERVED

# 3) return policy for the category
policy_rows = read_csv("policy_rules.csv")
policy_row = one(policy_rows, "policy_rules.csv", category=CATEGORY)
WINDOW = policy_row["return_window_days"]
CONDITION = policy_row["condition"]

md = f"""# offer-page line numbers — {SKU} (US market)

| Number | Value |
|---|---|
| Approved price (USD) | {PRICE} |
| Available at warehouse {WAREHOUSE} | {AVAILABLE} |
| Return window (days) | {WINDOW} |

## Approved price — ${PRICE}
Source: company/prices_us.csv
check: prices_us.csv {SKU} price_usd={PRICE}

## Availability — {AVAILABLE} units at warehouse {WAREHOUSE}
available = on_hand − reserved from the same row (computed above, not the ready-made column in the file).
Source: company/stock.csv
check: stock.csv {SKU}@{WAREHOUSE} available={AVAILABLE}

## Return policy (category {CATEGORY}) — {WINDOW} days, condition: {CONDITION}
Source: company/policy_rules.csv
check: policy_rules.csv {CATEGORY} return_window_days={WINDOW}
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(md)

print(f"OK: numbers.md — price={PRICE} available={AVAILABLE} window={WINDOW}")
