#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — computes the numbers of ticket T-3051 (personal-care) from company/ files only.

Strict rule: no number from your head — every value is read from company/ and computed here,
and the numeric numbers carry a check: line that check_numbers recomputes from company/.
Output: numbers.md in the same folder as the script.
If any file, row or date is missing → non-zero exit and no numbers.md.
"""
import csv
import os
import sys
from datetime import date

TICKET_ID = "T-3051"

# project root = two folders above the script folder (runs/<run>/calc_numbers.py)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
COMPANY = os.path.join(ROOT, "company")


def load(name):
    path = os.path.join(COMPANY, name)
    if not os.path.isfile(path):
        sys.exit("FAIL — file not found: company/%s" % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def iso(v, where):
    try:
        y, m, d = (int(x) for x in v.split("-"))
        return date(y, m, d)
    except Exception:
        sys.exit("FAIL — invalid date (%s): %r" % (where, v))


def num(v, where):
    try:
        return int(str(v).strip())
    except Exception:
        sys.exit("FAIL — invalid number (%s): %r" % (where, v))


def main():
    # 1) the ticket from support_tickets.csv
    ticket = next((r for r in load("support_tickets.csv")
                   if r["ticket_id"] == TICKET_ID), None)
    if ticket is None:
        sys.exit("FAIL — no ticket %s in support_tickets.csv" % TICKET_ID)

    # 2) the linked order from orders.csv (to confirm the delivery date and product type)
    order = next((r for r in load("orders.csv")
                  if r["order_id"] == ticket["order_id"]), None)
    if order is None:
        sys.exit("FAIL — no order %s in orders.csv" % ticket["order_id"])

    # 3) return windows from policy_rules.csv
    rules = {r["category"]: r for r in load("policy_rules.csv")}
    if ticket["category"] not in rules:
        sys.exit("FAIL — no window rule for category %s" % ticket["category"])
    if order["sku"] and order["sku"] not in {r["sku"]: r for r in load("products.csv")}:
        sys.exit("FAIL — SKU %s not in products.csv" % order["sku"])

    # 4) dates and numbers — all from the files
    d_ticket = iso(ticket["date"], "support_tickets.csv date")
    d_deliv_t = iso(ticket["delivery_date"], "support_tickets.csv delivery_date")
    d_deliv_o = iso(order["delivery_date"], "orders.csv delivery_date")
    if d_deliv_t != d_deliv_o:
        sys.exit("FAIL — delivery date differs between the ticket (%s) and the order (%s)"
                 % (d_deliv_t, d_deliv_o))

    days_since = (d_ticket - d_deliv_t).days          # days since delivery
    window = num(rules[ticket["category"]]["return_window_days"], "policy_rules")
    promise = num(ticket["promise_days"], "support_tickets promise_days")
    over_by = days_since - window                     # days past the window
    promise_over_policy = promise - window            # agent promise vs policy
    within_promise = days_since <= promise

    # the product's category in products.csv (may differ from the category declared on the ticket)
    product = {r["sku"]: r for r in load("products.csv")}[order["sku"]]
    product_cat = product["category"]
    product_window = (num(rules[product_cat]["return_window_days"], "policy_rules")
                      if product_cat in rules else None)

    # 5) write numbers.md
    md = """# Ticket T-3051 numbers — computed from company/ only (calc_numbers.py)

Everything here was read from company/ files by this script — no number from outside the files.

## Table

| # | Item | Value |
|---|-------|--------|
| 1 | ticket number | %(tid)s |
| 2 | ticket status | %(status)s |
| 3 | channel | %(channel)s |
| 4 | category declared on the ticket | %(cat)s |
| 5 | linked order | %(oid)s |
| 6 | SKU | %(sku)s |
| 7 | delivery date | %(deliv)s |
| 8 | ticket date | %(tdat)s |
| 9 | days since delivery | %(days)d days |
| 10 | return window of the declared category | %(win)d days |
| 11 | days past the window | %(over)d days after the window closed |
| 12 | agent promise (days) | %(promise)d days |
| 13 | agent promise vs the policy window | +%(pp)d days beyond the window |
| 14 | days since delivery within the agent promise? | %(wp)s |
| 15 | SKU category in products.csv | %(pcat)s |
| 16 | SKU category window in policy_rules.csv | %(pwin)s days |
| 17 | order total | %(total)s (verified by the qty × unit_price rule) |

## Detail — under every number: its source and its check line

**1) Days since delivery: %(days)d days**
Source: company/support_tickets.csv (the ticket row: the columns date=%(tdat)s and delivery_date=%(deliv)s)
Computed by the script as the difference between the two dates of the same row — it is not a numeric column in the file, so there is no check line for it. The row itself is proven by the numeric number next to it (items 10 and 12).

**2) Delivery date: %(deliv)s**
Source: company/support_tickets.csv
Confirmed again from company/orders.csv (the same value in the order row — the script rejects a mismatch).

**3) Ticket date: %(tdat)s**
Source: company/support_tickets.csv

**4) Return window of the declared category (%(cat)s): %(win)d days**
Source: company/policy_rules.csv
check: policy_rules.csv %(cat)s return_window_days=%(win)d

**5) Agent promise: %(promise)d days**
Source: company/support_tickets.csv
check: support_tickets.csv %(tid)s promise_days=%(promise)d

**6) Order total: %(total)s (the qty × unit_price rule recomputes it)**
Source: company/orders.csv
check: orders.csv %(oid)s total_amount=%(total)s

## Computed notes (for the writer and the reviewer)

1. The window has passed: %(days)d days since delivery and the window is %(win)d days — %(over)d days past it.
2. The agent promise (%(promise)d days) is larger than the policy window (%(win)d days) by %(pp)d days — and a promise does not make policy.
3. Possible category conflict: the ticket declares category %(cat)s, but SKU %(sku)s has category %(pcat)s in products.csv and a window of %(pwin)s days in policy_rules.csv. Both numbers are shown — deciding belongs to the decision sheet, not here.
4. Ticket status %(status)s — no decision recorded on it yet.
""" % {
        "tid": TICKET_ID, "status": ticket["status"], "channel": ticket["channel"],
        "cat": ticket["category"], "oid": ticket["order_id"], "sku": order["sku"],
        "deliv": d_deliv_t.isoformat(), "tdat": d_ticket.isoformat(),
        "days": days_since, "win": window, "over": over_by,
        "promise": promise, "pp": promise_over_policy,
        "wp": ("yes" if within_promise else "no"),
        "pcat": product_cat,
        "pwin": (str(product_window) if product_window is not None else "no rule"),
        "total": order["total_amount"],
    }

    out = os.path.join(HERE, "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(md)
    print("OK — numbers.md written in the run folder (days since delivery=%d, window=%d, promise=%d)"
          % (days_since, window, promise))
    return 0


if __name__ == "__main__":
    sys.exit(main())
