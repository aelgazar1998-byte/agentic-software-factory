#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — the numbers for ticket T-3051 are derived from company/ files only,
never from anyone's head.

Reads:
  company/support_tickets.csv  — the ticket row (date, order, category, agent promise, delivery)
  company/orders.csv           — the order row (the delivery date — matched with the support ticket)
  company/policy_rules.csv     — the return window for the product category
and writes numbers.md in the script's own folder: a table of numbers + a "Source:" line and a
"`check: <file.csv> <key> <col>=<number>`" line for every number that has a real column in company/
(check_numbers recomputes from them and rejects any number that is not derived).

Relative paths only. No writes inside company/.
"""
import csv
import os
import sys
from datetime import date

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.normpath(os.path.join(RUN_DIR, "..", "..", "company"))
TICKET_ID = "T-3051"


def fail(msg):
    print("FAIL: " + msg)
    sys.exit(1)


def load(name):
    path = os.path.join(COMPANY, name)
    if not os.path.isfile(path):
        fail("the company/%s file does not exist." % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def one(rows, key_col, key, source):
    for r in rows:
        if r.get(key_col) == key:
            return r
    fail("no row in %s with key %s." % (source, key))


def as_date(v, label, source):
    try:
        return date.fromisoformat(v)
    except (TypeError, ValueError):
        fail("invalid date in %s (%s): %r" % (source, label, v))


def as_int(v, label, source):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        fail("non-numeric value in %s (%s): %r" % (source, label, v))


def main():
    # 1) the ticket row
    t = one(load("support_tickets.csv"), "ticket_id", TICKET_ID,
            "company/support_tickets.csv")
    order_id = t.get("order_id", "")
    category = t.get("category", "")

    # 2) the order row — the delivery date must match what the ticket says
    o = one(load("orders.csv"), "order_id", order_id, "company/orders.csv")
    d_deliv_t = as_date(t.get("delivery_date"), "delivery_date",
                        "company/support_tickets.csv")
    d_deliv_o = as_date(o.get("delivery_date"), "delivery_date",
                        "company/orders.csv")
    if d_deliv_t != d_deliv_o:
        fail("the delivery date differs between support_tickets.csv (%s) and orders.csv (%s)."
             % (d_deliv_t, d_deliv_o))

    # 3) the category rule
    rule = one(load("policy_rules.csv"), "category", category,
               "company/policy_rules.csv")
    window = as_int(rule.get("return_window_days"), "return_window_days",
                    "company/policy_rules.csv")

    d_ticket = as_date(t.get("date"), "date", "company/support_tickets.csv")
    promise = as_int(t.get("promise_days"), "promise_days",
                     "company/support_tickets.csv")

    # 4) the calculation — all derived from the rows above
    days_elapsed = (d_ticket - d_deliv_t).days
    days_over = days_elapsed - window
    promise_over = promise - window
    if days_elapsed < 0:
        fail("the ticket date is before the delivery date — illogical data.")

    # 5) write numbers.md next to it
    out = []
    add = out.append
    add("# Numbers for ticket %s — computed by a script from company/" % TICKET_ID)
    add("")
    add("| Item | Value | Source |")
    add("|---|---|---|")
    add("| Category | %s | company/support_tickets.csv |" % category)
    add("| Delivery date | %s | company/support_tickets.csv — matches company/orders.csv (order %s) |"
        % (d_deliv_t.isoformat(), order_id))
    add("| Ticket date | %s | company/support_tickets.csv |" % d_ticket.isoformat())
    add("| Days since delivery | %d days | computed by the script: ticket date − delivery date |"
        % days_elapsed)
    add("| Return window for category %s | %d days | company/policy_rules.csv |" % (category, window))
    add("| Agent promise | %d days | company/support_tickets.csv |" % promise)
    add("| Days over the window | %d days | computed by the script: %d − %d |"
        % (days_over, days_elapsed, window))
    add("| Agent promise past the window | %d days | computed by the script: %d − %d |"
        % (promise_over, promise, window))
    add("| Ticket status | %s | company/support_tickets.csv |" % t.get("status", ""))
    add("")
    add("## Check lines (recomputed via check_numbers)")
    add("")
    add("**Agent promise = %d**" % promise)
    add("")
    add("Source: company/support_tickets.csv")
    add("")
    add("check: support_tickets.csv %s promise_days=%d" % (TICKET_ID, promise))
    add("")
    add("**Return window for category %s = %d**" % (category, window))
    add("")
    add("Source: company/policy_rules.csv")
    add("")
    add("check: policy_rules.csv %s return_window_days=%d" % (category, window))
    add("")
    add("Note: 'days since delivery' (%d) and 'days over the window' (%d) are derived by calculation"
        % (days_elapsed, days_over))
    add("in calc_numbers.py from the dates in company/support_tickets.csv and company/orders.csv —")
    add("they have no direct numeric column in the files, so their proof is the two Source lines above,")
    add("which check_numbers re-verifies (promise_days and return_window_days).")
    add("")

    path = os.path.join(RUN_DIR, "numbers.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("PASS — numbers.md written: days elapsed=%d, window=%d, promise=%d, over by=%d"
          % (days_elapsed, window, promise, days_over))
    sys.exit(0)


if __name__ == "__main__":
    main()
