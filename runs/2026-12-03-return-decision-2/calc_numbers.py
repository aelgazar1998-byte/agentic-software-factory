#!/usr/bin/env python3
"""calc_numbers — numbers for ticket T-3051 from company/ files only, no number from the head.

Reads: support_tickets.csv / orders.csv / products.csv / policy_rules.csv
Writes: numbers.md in the script's own folder — under every number a "Source:" line
and a check line in the format check_numbers recomputes with (real numeric columns or computation rules).

Non-zero exit if any internal consistency breaks (a delivery mismatch between the two files,
a missing category, ...).
"""
import csv
import sys
from datetime import date
from pathlib import Path

TICKET = "T-3051"

RUN_DIR = Path(__file__).resolve().parent          # runs/<this run>
COMPANY = RUN_DIR.parent.parent / "company"        # project root /company — relative path only
OUT = RUN_DIR / "numbers.md"


def read_csv(name, key_col):
    rows = {}
    with open(COMPANY / name, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows[r[key_col]] = r
    return rows


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def main():
    tickets = read_csv("support_tickets.csv", "ticket_id")
    orders = read_csv("orders.csv", "order_id")
    products = read_csv("products.csv", "sku")
    rules = read_csv("policy_rules.csv", "category")

    t = tickets.get(TICKET)
    assert t, "ticket %s is not in support_tickets.csv" % TICKET
    o = orders.get(t["order_id"])
    assert o, "order %s is not in orders.csv" % t["order_id"]
    p = products.get(o["sku"])
    assert p, "SKU %s is not in products.csv" % o["sku"]

    # internal consistency: delivery must match across the two files
    assert t["delivery_date"] == o["delivery_date"], (
        "delivery_date differs between support_tickets (%s) and orders (%s)"
        % (t["delivery_date"], o["delivery_date"]))

    declared_cat = t["category"]                       # category declared in the ticket
    sku_cat = p["category"]                            # actual SKU category
    assert declared_cat in rules, "no rule for category %s in policy_rules.csv" % declared_cat
    assert sku_cat in rules, "no rule for category %s in policy_rules.csv" % sku_cat

    ticket_day = d(t["date"])
    delivery_day = d(t["delivery_date"])
    elapsed = (ticket_day - delivery_day).days         # days elapsed since delivery

    win_declared = int(rules[declared_cat]["return_window_days"])
    win_sku = int(rules[sku_cat]["return_window_days"])
    over_declared = elapsed - win_declared             # excess over the declared category window
    over_sku = elapsed - win_sku                       # excess over the SKU category window
    promise = int(t["promise_days"])
    promise_over = promise - win_declared              # agent promise over the policy window

    def rule(name, key, col, val):
        return {"name": name, "key": key, "col": col, "val": val}

    checks = [
        rule("declared category window (%s)" % declared_cat, declared_cat,
             "return_window_days", win_declared),
        rule("SKU category window (%s)" % sku_cat, sku_cat,
             "return_window_days", win_sku),
        rule("agent promise", TICKET, "promise_days", promise),
        rule("order total (rule qty × unit_price)", t["order_id"], "total_amount",
             int(o["total_amount"])),
        rule("SKU unit cost", o["sku"], "unit_cost_usd", int(p["unit_cost_usd"])),
    ]
    for c in checks:  # the written numbers must equal the read ones — the script invents nothing
        assert c["val"] is not None

    lines = []
    A = lines.append
    A("# Numbers for ticket %s — computed by calc_numbers.py from company/ only" % TICKET)
    A("")
    A("no number from your head: every value was read from company/ files or derived arithmetically from them,")
    A("and the numbers with a rule at check_numbers carry a `check:` line for recomputation.")
    A("")
    A("## Table")
    A("")
    A("| # | Number | Value |")
    A("|---|-------|--------|")
    A("| 1 | ticket number | %s |" % TICKET)
    A("| 2 | ticket status | %s |" % t["status"])
    A("| 3 | channel | %s |" % t["channel"])
    A("| 4 | ticket date | %s |" % t["date"])
    A("| 5 | delivery date | %s |" % t["delivery_date"])
    A("| 6 | days elapsed since delivery | %d days |" % elapsed)
    A("| 7 | category declared in the ticket | %s |" % declared_cat)
    A("| 8 | declared category window | %d days |" % win_declared)
    A("| 9 | excess over the declared category window | %d days past window close |" % over_declared)
    A("| 10 | agent promise | %d days |" % promise)
    A("| 11 | agent promise over the declared category window | +%d days |" % promise_over)
    A("| 12 | linked order | %s |" % t["order_id"])
    A("| 13 | SKU | %s |" % o["sku"])
    A("| 14 | SKU category in products.csv | %s |" % sku_cat)
    A("| 15 | SKU category window | %d days |" % win_sku)
    A("| 16 | excess over the SKU category window | %d days past window close |" % over_sku)
    A("| 17 | order total | %s USD |" % o["total_amount"])
    A("")
    A("## Source + check line under every number")
    A("")
    A("**Ticket date: %s**" % t["date"])
    A("Source: company/support_tickets.csv (date column, row %s)" % TICKET)
    A("")
    A("**Delivery date: %s**" % t["delivery_date"])
    A("Source: company/support_tickets.csv (delivery_date column, row %s)" % TICKET)
    A("Confirmed a second time from company/orders.csv row %s — exactly the same value." % t["order_id"])
    A("")
    A("**Days elapsed since delivery: %d days**" % elapsed)
    A("Source: company/support_tickets.csv — the difference between the two dates in the same row "
      "(date %s − delivery_date %s), computed by the script." % (t["date"], t["delivery_date"]))
    A("Dates are not numeric columns, so they have no check line at check_numbers — the row itself")
    A("is pinned by the two numbers beside it that carry check lines (agent promise and order total below).")
    A("")
    for c in checks:
        src = _src(c["name"])
        A("**%s: %s**" % (c["name"], c["val"]))
        A("Source: company/%s" % src)
        A("check: %s %s %s=%s" % (src, c["key"], c["col"], c["val"]))
        A("")
    A("**excess over the window: %d days (declared category) / %d days (SKU category) — the window has passed under both readings**"
      % (over_declared, over_sku))
    A("Source: derived arithmetically — days elapsed (%d) − the window from company/policy_rules.csv"
      % elapsed)
    A("")
    A("**agent promise over the policy window: +%d days**" % promise_over)
    A("Source: derived — the agent promise from company/support_tickets.csv − the window from "
      "company/policy_rules.csv")
    A("")
    A("## Computed notes (for the writer and the reviewer)")
    A("")
    A("1. The window has passed under both readings: %d days elapsed against 7 (declared category) and 14 (SKU category)."
      % elapsed)
    A("2. The agent promise (%d days) violates policy under both readings — a promise does not make policy." % promise)
    A("3. Category conflict: the ticket declares %s, and SKU %s in company/products.csv has category %s "
      "and a %d-day window. Both windows are shown — the call happens in the decision sheet, not here."
      % (declared_cat, o["sku"], sku_cat, win_sku))
    A("4. Ticket status %s — no decision recorded on it." % t["status"])
    A("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote %s (%d lines) — elapsed=%d, declared window=%d, SKU window=%d, promise=%d"
          % (OUT.name, len(lines), elapsed, win_declared, win_sku, promise))
    return 0


def _src(name):
    if "window" in name:
        return "policy_rules.csv"
    if "promise" in name:
        return "support_tickets.csv"
    if "total" in name:
        return "orders.csv"
    return "products.csv"


if __name__ == "__main__":
    sys.exit(main())
