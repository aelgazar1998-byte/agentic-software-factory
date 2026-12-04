#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Computes the offer-page numbers for ATL-WM-105 (US market) from company/ files — no number from your head.
Writes numbers.md next to it with a table of numbers, and under every number a "Source: company/<file>" line and a "check:" line.
Check keys: prices_us.csv <sku> price_usd=<n> · stock.csv <sku>@<wh> available=<n> · policy_rules.csv <category> return_window_days=<n>
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"
MARKET_FILE = "prices_us.csv"

RUN_DIR = Path(__file__).resolve().parent
COMPANY = RUN_DIR.parent.parent / "company"
OUT = RUN_DIR / "numbers.md"


def die(msg):
    print(f"ERROR: {msg}")
    sys.exit(1)


def rows(name):
    with (COMPANY / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def guard_current(name):
    """A file whose status in index.json is old is rejected."""
    idx = json.loads((COMPANY / "index.json").read_text(encoding="utf-8"))
    st = idx.get("files", {}).get(name, {}).get("status", "unknown")
    if st == "old":
        die(f"{name} status=old — rejected")
    return st


def approved_price():
    """The latest valid price (valid_from <= today) for the SKU from the US market list."""
    today = date.today().isoformat()
    cand = [r for r in rows(MARKET_FILE)
            if r["sku"] == SKU and r["valid_from"] <= today]
    if not cand:
        die(f"no valid price for {SKU} in {MARKET_FILE} (valid_from <= {today})")
    r = max(cand, key=lambda r: r["valid_from"])
    return int(r["price_usd"]), r["valid_from"]


def available_stock():
    """available = on_hand − reserved, computed — the file's available column is only double-checked."""
    hits = [r for r in rows("stock.csv")
            if r["sku"] == SKU and r["warehouse"] == WAREHOUSE]
    if len(hits) != 1:
        die(f"expected one row for {SKU}@{WAREHOUSE} in stock.csv, found {len(hits)}")
    r = hits[0]
    on_hand, reserved = int(r["on_hand"]), int(r["reserved"])
    avail = on_hand - reserved
    if avail != int(r["available"]):
        print(f"WARNING: stock.csv available column={r['available']} != computed {avail} — the computed value is the approved one")
    return on_hand, reserved, avail


def return_policy():
    hits = [r for r in rows("policy_rules.csv") if r["category"] == CATEGORY]
    if len(hits) != 1:
        die(f"expected one row for category {CATEGORY} in policy_rules.csv, found {len(hits)}")
    r = hits[0]
    return int(r["return_window_days"]), r["condition"], r["notes"]


def main():
    for f in (MARKET_FILE, "stock.csv", "policy_rules.csv"):
        guard_current(f)

    price, valid_from = approved_price()
    on_hand, reserved, avail = available_stock()
    window, condition, notes = return_policy()

    items = [
        ("the approved price (US market)", f"${price}",
         "company/prices_us.csv", f"check: prices_us.csv {SKU} price_usd={price}"),
        ("available at warehouse " + WAREHOUSE, f"{avail} units",
         "company/stock.csv", f"check: stock.csv {SKU}@{WAREHOUSE} available={avail}"),
        ("return window", f"{window} days",
         "company/policy_rules.csv", f"check: policy_rules.csv {CATEGORY} return_window_days={window}"),
    ]

    lines = [
        "# Offer page numbers — ATL-WM-105 (US market)",
        "",
        f"- Product: {SKU}",
        f"- Price file: {MARKET_FILE} (valid_from {valid_from})",
        f"- Warehouse: {WAREHOUSE} — available = on_hand({on_hand}) − reserved({reserved}) = {avail}",
        f"- Category: {CATEGORY} — Condition: {condition} — {notes}",
        "",
        "| Item | Value |",
        "|---|---|",
    ]
    for label, val, _, _ in items:
        lines.append(f"| {label} | {val} |")
    lines += ["", "## detail of every number (Source + check)", ""]
    for label, val, src, chk in items:
        lines += [f"- {label} = {val}", f"  Source: {src}", f"  {chk}", ""]

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"OK: {OUT.relative_to(RUN_DIR.parent.parent)}")


if __name__ == "__main__":
    main()
