#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers.py — computes the offer-page line numbers from company/ files for product ATL-WM-105 (US market).

Reads (relative paths to the company/ folder at the factory root):
  company/prices_us.csv      -> the approved price
  company/stock.csv          -> on_hand / reserved at warehouse WH-CAI-1 (available = on_hand - reserved)
  company/policy_rules.csv   -> the return window for the kitchen-small category

Writes numbers.md in its own folder: a table of numbers + under each number
  a "Source: company/<file>" line and a "check: <file.csv> <key> <column>=<number>" line.

Any failure (missing row / price not yet valid / available not equal to on_hand - reserved) = exit 1.
"""
import csv
import sys
from datetime import date
from pathlib import Path

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"
MARKET_PRICE_FILE = "prices_us.csv"

RUN_DIR = Path(__file__).resolve().parent
COMPANY = RUN_DIR.parent.parent / "company"
OUT = RUN_DIR / "numbers.md"


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def read_csv(name):
    path = COMPANY / name
    if not path.is_file():
        fail(f"missing file: company/{name}")
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def require(row, col, source):
    val = (row.get(col) or "").strip()
    if not val:
        fail(f"missing column {col} in company/{source}")
    return val


# --- the approved price (US market): the latest valid row (valid_from <= today) for the same sku ---
price_row = None
valid_from = None
for r in read_csv(MARKET_PRICE_FILE):
    if r.get("sku", "").strip() != SKU:
        continue
    vf = require(r, "valid_from", MARKET_PRICE_FILE)
    try:
        vf_date = date.fromisoformat(vf)
    except ValueError:
        fail(f"invalid valid_from date: {vf}")
    if vf_date <= date.today() and (valid_from is None or vf_date >= valid_from):
        price_row, valid_from = r, vf_date
if price_row is None:
    fail(f"no valid price for {SKU} in company/{MARKET_PRICE_FILE}")
price = int(require(price_row, "price_usd", MARKET_PRICE_FILE))

# --- availability: the sku@warehouse row from stock.csv, available = on_hand - reserved ---
stock_rows = [
    r
    for r in read_csv("stock.csv")
    if r.get("sku", "").strip() == SKU and r.get("warehouse", "").strip() == WAREHOUSE
]
if len(stock_rows) != 1:
    fail(f"expected exactly one row {SKU}@{WAREHOUSE} in company/stock.csv, found {len(stock_rows)}")
srow = stock_rows[0]
on_hand = int(require(srow, "on_hand", "stock.csv"))
reserved = int(require(srow, "reserved", "stock.csv"))
available = on_hand - reserved
csv_available = srow.get("available", "").strip()
if csv_available and int(csv_available) != available:
    fail(f"available in the file ({csv_available}) does not equal on_hand - reserved ({available})")

# --- return policy for the kitchen-small category ---
pol_rows = [r for r in read_csv("policy_rules.csv") if r.get("category", "").strip() == CATEGORY]
if len(pol_rows) != 1:
    fail(f"expected exactly one row for category {CATEGORY} in company/policy_rules.csv, found {len(pol_rows)}")
prow = pol_rows[0]
window_days = int(require(prow, "return_window_days", "policy_rules.csv"))
condition = require(prow, "condition", "policy_rules.csv")

# --- write numbers.md ---
lines = [
    f"# Offer page numbers — {SKU} (US market)",
    "",
    "| Item | Value |",
    "|---|---|",
    f"| Approved price (USD) | {price} |",
    f"| Price valid from | {valid_from.isoformat()} |",
    f"| Available at warehouse {WAREHOUSE} | {available} |",
    f"| on_hand stock ({WAREHOUSE}) | {on_hand} |",
    f"| reserved ({WAREHOUSE}) | {reserved} |",
    f"| Return window ({CATEGORY}) | {window_days} days |",
    f"| Return condition ({CATEGORY}) | {condition} |",
    "",
    "Source: company/" + MARKET_PRICE_FILE,
    f"check: {MARKET_PRICE_FILE} {SKU} price_usd={price}",
    f"check: {MARKET_PRICE_FILE} {SKU} valid_from={valid_from.isoformat()}",
    "",
    "Source: company/stock.csv",
    f"check: stock.csv {SKU}@{WAREHOUSE} on_hand={on_hand}",
    f"check: stock.csv {SKU}@{WAREHOUSE} reserved={reserved}",
    f"check: stock.csv {SKU}@{WAREHOUSE} available={available}",
    "",
    "Source: company/policy_rules.csv",
    f"check: policy_rules.csv {CATEGORY} return_window_days={window_days}",
    "",
]
OUT.write_text("\n".join(lines), encoding="utf-8")
print(f"OK: {OUT.relative_to(RUN_DIR.parent.parent)}")
