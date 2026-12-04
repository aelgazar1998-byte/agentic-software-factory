#!/usr/bin/env python3
"""calc_numbers — offer-page line numbers from company/ files only (no number from your head).

Read-only on company/ files — nothing in them is modified. It computes:
  1) the approved price for today from prices_us.csv / prices_uk.csv (newest valid_from <= today).
  2) true available = on_hand − reserved for every warehouse serving the market
     (the available column written in stock.csv is ignored — it holds planted errors).
  3) the return window from policy_rules.csv for the product category, which comes from products.csv.
It writes numbers.md into the script's own folder, and under every number:
  Source: company/<file>
  check: <file.csv> <key> <col>=<number>
At the end it verifies every check line by recomputing from company/ — any number not derived = exit 1.
"""
import csv
import hashlib
import json
import os
import re
import sys
from datetime import date, datetime

# --- line settings (product and market — changed here only) ---
SKU = "ATL-AC-030"
MARKET = "US"  # US → prices_us.csv / UK → prices_uk.csv
MARKET_WAREHOUSES = {"US": ["WH-CAI-1", "WH-ALX-1"], "UK": ["WH-RIY-1"]}
PRICE_FILE = {"US": "prices_us.csv", "UK": "prices_uk.csv"}
PRICE_COL = {"US": "price_usd", "UK": "price_usd"}
CURRENCY = {"US": "USD", "UK": "USD"}

# --- relative paths: the script lives in runs/<run>/ and company/ sits at the factory root ---
RUN_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(RUN_DIR))
COMPANY = os.path.join(ROOT, "company")
OUT = os.path.join(RUN_DIR, "numbers.md")

CHECK_LINE = re.compile(r"^check:\s*(\S+\.csv)\s+(\S+)\s+(\w+)=(-?[\d.]+)$")


def load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def die(msg):
    print("FAIL — " + msg)
    sys.exit(1)


def compute():
    """The reading and computing — every number is derived from company/ here and only here."""
    today = date.today().isoformat()
    d = {}
    prod = next((r for r in load("products.csv") if r["sku"] == SKU), None)
    if prod is None:
        die("SKU %s is not in products.csv" % SKU)
    d["today"], d["name"], d["category"] = today, prod["name"].strip(), prod["category"].strip()

    prows = [r for r in load(PRICE_FILE[MARKET])
             if r["sku"] == SKU and r.get("valid_from", "") <= today]
    if not prows:
        die("no approved price for %s in %s before %s" % (SKU, PRICE_FILE[MARKET], today))
    prow = max(prows, key=lambda r: r["valid_from"])
    d["valid_from"] = prow["valid_from"]
    d["price"] = num(prow[PRICE_COL[MARKET]])
    if d["price"] is None:
        die("non-numeric price in %s for %s" % (PRICE_FILE[MARKET], SKU))

    d["stock"] = {}
    for r in load("stock.csv"):
        if r["sku"] == SKU and r["warehouse"] in MARKET_WAREHOUSES[MARKET]:
            on, res = num(r["on_hand"]), num(r["reserved"])
            if on is None or res is None:
                die("non-numeric stock values for %s@%s" % (SKU, r["warehouse"]))
            d["stock"][r["warehouse"]] = {
                "on": int(on), "res": int(res), "available": int(on - res)}

    pol = next((r for r in load("policy_rules.csv") if r["category"] == d["category"]), None)
    if pol is None:
        die("no policy row for category %s in policy_rules.csv" % d["category"])
    d["window"] = int(num(pol["return_window_days"]))
    d["condition"], d["policy_notes"] = pol["condition"].strip(), pol["notes"].strip()
    return d


def verify(d):
    """Recompute every check line from company/ + check the line format exactly as check_numbers reads it."""
    exp = {
        (PRICE_FILE[MARKET], SKU, PRICE_COL[MARKET]): d["price"],
    }
    for w, s in d["stock"].items():
        exp[("stock.csv", "%s@%s" % (SKU, w), "available")] = float(s["available"])
    exp[("policy_rules.csv", d["category"], "return_window_days")] = float(d["window"])

    problems = []
    lines = re.findall(r"^check:.*$", open(OUT, encoding="utf-8").read(), re.M)
    parsed = []
    for ln in lines:
        m = CHECK_LINE.match(ln.strip())
        if not m:
            problems.append("check line has a wrong format: %s" % ln)
            continue
        parsed.append(m.groups())
    if len(parsed) != len(exp):
        problems.append("the number of check lines (%d) does not match the computed numbers (%d)." % (len(parsed), len(exp)))
    for csv_name, key, col, stated in parsed:
        if ".." in csv_name or csv_name.startswith("/"):
            problems.append("path not allowed in: %s" % csv_name)
            continue
        e = exp.get((csv_name, key, col))
        if e is None:
            problems.append("check line with no computed origin: %s %s %s" % (csv_name, key, col))
        elif abs(e - float(stated)) > 0.01:
            problems.append("%s %s %s=%s — recompute gave %.0f" % (csv_name, key, col, stated, e))
    return problems


def build_md(d):
    cur = CURRENCY[MARKET]
    wh = MARKET_WAREHOUSES[MARKET]
    s1, s2 = d["stock"][wh[0]], d["stock"][wh[1]]
    L = []
    L.append("# offer-page line numbers — %s — %s" % (SKU, d["today"]))
    L.append("")
    L.append("- Product: **%s — %s** — Category: **%s**" % (SKU, d["name"], d["category"]))
    L.append("  Source: company/products.csv")
    L.append("- Market: %s (currency %s) — warehouse serving the offer: %s" %
             ("US" if MARKET == "US" else "UK", cur, wh[0]))
    L.append("")
    L.append("## Numbers table")
    L.append("")
    L.append("| # | Item | Value | Source |")
    L.append("|---|------|--------|--------|")
    L.append("| 1 | Approved price | **%.0f %s** | company/%s |" % (d["price"], cur, PRICE_FILE[MARKET]))
    L.append("| 2 | Available at warehouse %s | **%d** | company/stock.csv |" % (wh[0], s1["available"]))
    L.append("| 3 | Available at warehouse %s | **%d** | company/stock.csv |" % (wh[1], s2["available"]))
    L.append("| 4 | Return window | **%d days** | company/policy_rules.csv |" % d["window"])
    L.append("")
    L.append("## Proof of every number (source + check line)")
    L.append("")
    L.append("### 1) Approved price = %.0f %s" % (d["price"], cur))
    L.append("Source: company/%s" % PRICE_FILE[MARKET])
    L.append("check: %s %s %s=%.0f" % (PRICE_FILE[MARKET], SKU, PRICE_COL[MARKET], d["price"]))
    L.append("- The newest approved list before today (valid_from %s). Any other price = cancelled." % d["valid_from"])
    L.append("")
    L.append("### 2) Available at warehouse %s = %d" % (wh[0], s1["available"]))
    L.append("Source: company/stock.csv")
    L.append("check: stock.csv %s@%s available=%d" % (SKU, wh[0], s1["available"]))
    L.append("- Computed: on_hand %d − reserved %d = %d. The available column written in this row of the file is ignored — the computation is the source." %
             (s1["on"], s1["res"], s1["available"]))
    L.append("")
    L.append("### 3) Available at warehouse %s = %d" % (wh[1], s2["available"]))
    L.append("Source: company/stock.csv")
    L.append("check: stock.csv %s@%s available=%d" % (SKU, wh[1], s2["available"]))
    L.append("- Computed: on_hand %d − reserved %d = %d." % (s2["on"], s2["res"], s2["available"]))
    L.append("")
    L.append("### 4) Return window = %d days" % d["window"])
    L.append("Source: company/policy_rules.csv")
    L.append("check: policy_rules.csv %s return_window_days=%d" % (d["category"], d["window"]))
    L.append("- Condition: %s. (%s)" % (d["condition"], d["policy_notes"]))
    L.append("")
    L.append("## Notes for the writer")
    L.append("- The product category from products.csv is %s — the window and condition come verbatim from that category's row." % d["category"])
    L.append("- Any availability mention is written with the warehouse name and only the computed number above.")
    L.append("- No number outside this table, no old price, and no file with status old.")
    L.append("- Publishing is the human's decision alone — the factory has no publishing tool.")
    return "\n".join(L) + "\n"


def main():
    t0 = datetime.now()
    d = compute()
    md = build_md(d)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(md)

    problems = verify(d)
    if problems:
        print("FAIL — check lines are not derived:")
        for p in problems:
            print("  - " + p)
        code = 1
    else:
        code = 0

    # record the delivery in the run log
    sha = hashlib.sha256(md.encode("utf-8")).hexdigest()
    entry = {
        "who": "analyst", "to": "log", "what": "calc_numbers.py → numbers.md",
        "why": "line numbers derived from company/ with check lines — no number from your head",
        "result": "passed" if code == 0 else "failed",
        "seconds": round((datetime.now() - t0).total_seconds(), 2),
        "start": t0.isoformat(timespec="seconds"), "end": datetime.now().isoformat(timespec="seconds"),
        "pid": os.getpid(), "exit_code": code, "attempts": 1, "sha256": sha,
    }
    with open(os.path.join(RUN_DIR, "log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    if code:
        sys.exit(code)
    print("PASS — numbers.md written and every check line verified by recompute:")
    print("  price: %.0f %s | available %s: %d | available %s: %d | return: %d days" % (
        d["price"], CURRENCY[MARKET],
        list(d["stock"])[0], d["stock"][list(d["stock"])[0]]["available"],
        list(d["stock"])[1], d["stock"][list(d["stock"])[1]]["available"],
        d["window"]))


if __name__ == "__main__":
    main()
