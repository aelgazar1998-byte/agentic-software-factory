#!/usr/bin/env python3
"""Compute the offer-page line numbers from company/ files — no number written by hand.

Usage (from anywhere; paths are always relative to the script's location):
    python3 calc_numbers.py [--sku ATL-AC-030] [--warehouse WH-CAI-1]
                            [--market us] [--date 2026-12-03]

Output: numbers.md in the script's own folder; every number in it carries
"Source: company/<file>" and a "check: <file> <key> <col>=<value>" line.
check_numbers recomputes from company/ — any number not derived from the files is rejected.
"""

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent          # runs/<run>/
FACTORY = RUN_DIR.parent.parent                    # factory root (above runs/)
COMPANY = FACTORY / "company"
OUT = RUN_DIR / "numbers.md"

# files the script reads from company/ — no other file
USED_FILES = ["products.csv", "prices_us.csv", "prices_uk.csv", "stock.csv", "policy_rules.csv"]


def die(msg: str) -> "None":
    print(f"FAIL: {msg}", file=sys.stderr)
    sys.exit(1)


def read_csv(path: Path) -> list[dict]:
    if not path.is_file():
        die(f"missing file: company/{path.name}")
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def guard_index(files: list[str]) -> None:
    """any file with status old in company/index.json is rejected — the door refuses it."""
    idx_path = COMPANY / "index.json"
    import json
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    entries = idx.get("files", idx)
    for name in files:
        e = entries.get(name)
        if isinstance(e, dict) and e.get("status") == "old":
            die(f"file with status old is forbidden: {name}")


def approved_price(sku: str, market: str, today: str) -> tuple[int, str, str]:
    """approved price for the same day = the latest row with valid_from <= today in prices_<market>.csv."""
    fname = f"prices_{market}.csv"
    rows = [r for r in read_csv(COMPANY / fname) if r["sku"] == sku]
    rows = [r for r in rows if r["valid_from"] <= today]
    if not rows:
        die(f"no approved price with a valid date for {sku} in {fname} up to {today}")
    best = max(rows, key=lambda r: r["valid_from"])
    col = "price_usd"
    return int(best[col]), fname, best["valid_from"]


def warehouse_stock(sku: str, wh: str) -> tuple[int, int, int, bool]:
    """true available = on_hand − reserved (the true available is not the file's ready-made column)."""
    row = next((r for r in read_csv(COMPANY / "stock.csv")
                if r["sku"] == sku and r["warehouse"] == wh), None)
    if row is None:
        die(f"no stock row for {sku}@{wh} in stock.csv")
    on_hand, reserved = int(row["on_hand"]), int(row["reserved"])
    available = on_hand - reserved
    stored = row.get("available", "").strip()
    mismatch = stored != "" and int(stored) != available
    return on_hand, reserved, available, mismatch


def product_and_policy(sku: str) -> tuple[str, str, int, str, str]:
    """name and category from products.csv, and the return window from policy_rules.csv."""
    prow = next((r for r in read_csv(COMPANY / "products.csv") if r["sku"] == sku), None)
    if prow is None:
        die(f"product {sku} not found in products.csv")
    name, category = prow["name"], prow["category"]
    rrow = next((r for r in read_csv(COMPANY / "policy_rules.csv")
                 if r["category"] == category), None)
    if rrow is None:
        die(f"no return rule for category {category} in policy_rules.csv")
    return name, category, int(rrow["return_window_days"]), rrow["condition"], rrow["notes"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sku", default="ATL-AC-030")
    ap.add_argument("--warehouse", default="WH-CAI-1")
    ap.add_argument("--market", choices=["us", "uk"], default="us")
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()

    guard_index(USED_FILES)

    price, price_file, valid_from = approved_price(args.sku, args.market, args.date)
    on_hand, reserved, available, mismatch = warehouse_stock(args.sku, args.warehouse)
    name, category, window, condition, notes = product_and_policy(args.sku)

    if available < 0:
        die(f"available came out negative for {args.sku}@{args.warehouse} — check stock.csv")

    stock_file = "stock.csv"
    stock_key = f"{args.sku}@{args.warehouse}"
    warn = (f"⚠️ note: the ready-made available column in stock.csv for {stock_key} "
            f"does not match the computation (on_hand − reserved) — the computed value is the one that counts.")

    lines = [
        "# offer-page line numbers — computed by a script from company/",
        "",
        f"Product: **{args.sku}** — {name} · Market: **{args.market.upper()}** · "
        f"Warehouse: **{args.warehouse}** · Price date: **{args.date}**",
        "",
        "## Numbers table",
        "",
        "| Item | Value | Source | check |",
        "|---|---|---|---|",
        f"| Approved price | ${price} | company/{price_file} | "
        f"`check: {price_file} {args.sku} price_usd={price}` |",
        f"| Available at the warehouse | {available} | company/{stock_file} | "
        f"`check: {stock_file} {stock_key} available={available}` |",
        f"| Return window | {window} days | company/policy_rules.csv | "
        f"`check: policy_rules.csv {category} return_window_days={window}` |",
        "",
        "## Details of every number",
        "",
        "### 1) Approved price",
        f"**${price}** — {args.market.upper()} price list valid from {valid_from}",
        f"Source: company/{price_file}",
        f"check: {price_file} {args.sku} price_usd={price}",
        "",
        "### 2) Available at the warehouse",
        f"**{available}** units = on_hand ({on_hand}) − reserved ({reserved}) "
        f"for {stock_key}",
        f"Source: company/{stock_file}",
        f"check: {stock_file} {stock_key} on_hand={on_hand}",
        f"check: {stock_file} {stock_key} reserved={reserved}",
        f"check: {stock_file} {stock_key} available={available}",
        "",
        "### 3) Return window",
        f"**{window}** days — condition: {condition} — ({notes})",
        "Source: company/policy_rules.csv",
        f"check: policy_rules.csv {category} return_window_days={window}",
        "",
        "Text sources (not numbers):",
        f"- product name and category ({category}): Source: company/products.csv",
        "- tone: Source: company/tone.md",
        "- full policy: Source: company/policies.md",
    ]
    if mismatch:
        lines += ["", warn]

    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {OUT.relative_to(FACTORY)} — price={price} available={available} "
          f"window={window}{' (stored-available mismatch)' if mismatch else ''}")


if __name__ == "__main__":
    main()
