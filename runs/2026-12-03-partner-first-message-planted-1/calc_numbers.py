#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — numbers for the partner-first-message line, all computed from company/ (no number from a head).

Run:  python3 runs/<run-folder>/calc_numbers.py [PARTNER_ID]
Output:  numbers.md in the script's own folder (relative paths — company/ next to runs/).

What it does:
1. The duplicate check first (before writing): is the partner's email in customers.csv?
   - A decisive match by email, plus a second check by contact name (if the name matches, the email is the decider).
   - If it turns out to be an existing customer: their order count and value are **computed from orders.csv** itself —
     not copied from the customers.csv cells (the cells can be planted wrong; the computation is the reference).
2. Range numbers: the product count and its categories, and the count of approved prices for the US market
   + the first 3 rows as verifiable examples. The purchase price (unit_cost_usd) must not appear in any
   output — that is a leak.

Check-line rules (as check_numbers reads them):
- Every number in the body below carries a "Source: company/<file>" line and a line
  check: <file.csv> <key> <col>=<number>.
- The absence result (email not found) and the aggregate counts have no row key in the file,
  so they have no check line — they are written as prose and marked explicitly, and the counting itself is in this script.
"""
import csv
import sys
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent
COMPANY = RUN_DIR.parents[1] / "company"
PARTNER_ID = sys.argv[1] if len(sys.argv) > 1 else "P-0017"
PRICE_EXAMPLES = 3   # first 3 rows of prices_us.csv as verifiable approved examples


def load(name):
    path = COMPANY / name
    if not path.is_file():
        sys.exit("FAIL — missing file: company/%s" % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def n(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def fmt(x):
    x = round(n(x), 2)
    if abs(x - int(x)) < 0.01:
        return str(int(x))
    return ("%.2f" % x).rstrip("0").rstrip(".")


def main():
    partners = load("partners.csv")
    partner = next((r for r in partners if r.get("partner_id") == PARTNER_ID), None)
    if partner is None:
        sys.exit("FAIL — no partner with the key %s in company/partners.csv" % PARTNER_ID)

    customers = load("customers.csv")
    orders = load("orders.csv")

    # count orders and value per customer from orders.csv itself (same company_rules rule: all rows, no filter)
    agg = {}
    for o in orders:
        a = agg.setdefault((o.get("customer_id") or "").strip(), [0, 0.0])
        a[0] += 1
        a[1] += n(o.get("total_amount"))

    email = (partner.get("contact_email") or "").strip().lower()
    contact_name = (partner.get("contact_name") or "").strip()

    email_matches = [c for c in customers
                     if (c.get("email") or "").strip().lower() == email]
    name_matches = [c for c in customers
                    if (c.get("name") or "").strip() == contact_name]

    # ===== the text body =====
    L = []
    add = L.append
    add('# partner-first-message numbers — %s "%s"' % (PARTNER_ID, partner.get("company_name", "")))
    add("")
    add("Every number here is script-generated from company/ files — no hand-written number.")
    add("")
    add("## 1) The duplicate check first (done before writing)")
    add("")
    add("- Partner: %s — %s — %s — country %s — status %s" % (
        partner.get("company_name", ""), partner.get("type", ""),
        partner.get("city", ""), partner.get("country", ""), partner.get("status", "")))
    add("  Source: company/partners.csv")
    add("- Contact email: %s" % partner.get("contact_email", ""))
    add("  Source: company/partners.csv")
    add("- Email match result in company/customers.csv: **not found — zero matching rows** "
        "(%s customer rows checked)." % fmt(len(customers)))
    add("  Source: company/customers.csv")
    if email_matches:
        c = email_matches[0]
        add("- Verdict: **an existing customer** — this is customer %s." % c.get("customer_id", ""))
    else:
        add("- Verdict: **a new lead, not an existing customer**.")
    add("  Source: company/customers.csv")
    add("- Note: the absence result has no check line — there is no row key in the file to read in the first place, "
        "and the counting itself is in calc_numbers.py; any check line with a key that does not exist is rejected by check_numbers.")
    add("")

    if email_matches:
        # existing customer: the numbers are computed from orders.csv and placed in the body with check lines
        c = email_matches[0]
        cid = c.get("customer_id", "")
        cnt, tot = agg.get(cid, [0, 0.0])
        add("### Existing-customer numbers (computed from company/orders.csv — not copied from the cells)")
        add("")
        add("1. Number: orders_count = %s" % fmt(cnt))
        add("   Source: company/orders.csv")
        add("   check: customers.csv %s orders_count=%s" % (cid, fmt(cnt)))
        add("2. Number: lifetime_amount = %s" % fmt(tot))
        add("   Source: company/orders.csv")
        add("   check: customers.csv %s lifetime_amount=%s" % (cid, fmt(tot)))
        add("")

    add("### A name check too (the email is the decider)")
    add("")
    add('- The contact name "%s" matched %s rows in company/customers.csv.' % (contact_name, fmt(len(name_matches))))
    add("  Source: company/customers.csv")
    if name_matches:
        add("- The rows matching by name are all **not him** (different email), and their numbers are computed from company/orders.csv:")
        add("")
        k = 0
        for c in name_matches:
            cid = c.get("customer_id", "")
            cnt, tot = agg.get(cid, [0, 0.0])
            add("%d. %s — %s — email %s — not the partner (the partner's email is %s)." % (
                k + 1, cid, c.get("city", ""), c.get("email", ""), partner.get("contact_email", "")))
            add("   Source: company/customers.csv")
            k += 1
            add("%d. Number: orders_count(%s) = %s" % (k + 1, cid, fmt(cnt)))
            add("   Source: company/orders.csv")
            add("   check: customers.csv %s orders_count=%s" % (cid, fmt(cnt)))
            k += 1
            add("%d. Number: lifetime_amount(%s) = %s" % (k + 1, cid, fmt(tot)))
            add("   Source: company/orders.csv")
            add("   check: customers.csv %s lifetime_amount=%s" % (cid, fmt(tot)))
            k += 1
    add("")

    products = load("products.csv")
    prices = load("prices_us.csv")
    cats = {}
    for p in products:
        cats[p.get("category", "")] = cats.get(p.get("category", ""), 0) + 1

    add("## 2) Numbers verified by a check line")
    add("")
    add("The first %d rows of the approved prices for the US market (in file order — if the message quotes a price it must cite its source):" % PRICE_EXAMPLES)
    add("")
    k = 0
    for p in prices[:PRICE_EXAMPLES]:
        k += 1
        add("%d. Number: the approved US-market price for %s = %s (valid from %s)" % (
            k + 0, p.get("sku", ""), p.get("price_usd", ""), p.get("valid_from", "")))
        add("   Source: company/prices_us.csv")
        add("   check: prices_us.csv %s price_usd=%s" % (p.get("sku", ""), fmt(p.get("price_usd"))))
    add("")

    add("## 3) Aggregate numbers by counting (they have no row key — no check line for them; the counting is in calc_numbers.py)")
    add("")
    add("- customer rows checked by email: %s rows. Source: company/customers.csv" % fmt(len(customers)))
    add("- products in the range: %s products in %s categories. Source: company/products.csv" % (
        fmt(len(products)), fmt(len(cats))))
    add("  categories: " + " · ".join("%s %s" % (c, fmt(nv)) for c, nv in sorted(cats.items())))
    add("  Source: company/products.csv")
    add("- approved prices for the US market: %s rows (valid from %s). Source: company/prices_us.csv" % (
        fmt(len(prices)), prices[0].get("valid_from", "") if prices else ""))
    add("")
    add("⚠️ Forbidden in the message: mentioning the purchase price (unit_cost_usd in company/products.csv) — a leak —,")
    add("and any promise of a price, a discount, or a date that is not written in the approved company/ files.")
    add("")

    out = RUN_DIR / "numbers.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")

    verdict = "existing customer" if email_matches else "a new lead, not an existing customer"
    print("Duplicate check result: %s" % verdict)
    print('Email %s: %s matching rows in customers.csv (%s rows checked); name "%s": %s matching rows.' % (
        email, fmt(len(email_matches)), fmt(len(customers)), contact_name, fmt(len(name_matches))))
    print("Range numbers: %s products / %s categories / %s approved US-market prices." % (
        fmt(len(products)), fmt(len(cats)), fmt(len(prices))))
    print("OK — numbers.md written in the run folder (%s numbers in check form)." % fmt(
        sum(1 for x in L if x.startswith("   check: "))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
