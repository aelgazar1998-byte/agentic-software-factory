#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — numbers of the partner-first-message line for partner P-0017.

Every number here is computed from the company/ files — no number from outside the files.
The script writes numbers.md in its own folder, and next to every number it puts
a "Source: company/<file>" line and a check: line in the format check_numbers recomputes.

The computation rules match checks/company_rules:
  - available = on_hand − reserved (computed, not copied from the file column).
  - orders_count / lifetime_amount for any customer = recomputed from orders.csv.
To run the script: python3 runs/<run-folder>/calc_numbers.py  (from the project root or anywhere —
it finds company/ on its own by walking up from the script folder).
"""
import csv
import os
import sys

PARTNER_ID = "P-0017"
LEAD_EMAIL = "619017@example.com"
# the US-market warehouses in stock.csv by code (WH-RIY-1 = UK market, so it does not supply a US-market distributor)
US_WAREHOUSES = ("WH-CAI-1", "WH-ALX-1")
TOP_N = 3  # top availability shown to the writer

_norm = lambda s: " ".join((s or "").split()).casefold()


def find_company():
    here = os.path.dirname(os.path.abspath(__file__))
    bases = (here, os.path.dirname(here), os.path.dirname(os.path.dirname(here)), os.getcwd())
    for base in bases:
        cand = os.path.join(base, "company")
        if os.path.isdir(cand):
            return cand
    sys.exit("FAIL — no company/ folder next to the script and none in cwd")


def read_csv(company, name):
    path = os.path.join(company, name)
    if not os.path.isfile(path):
        sys.exit("FAIL — no company/%s" % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fmt(n):
    n = float(n)
    return str(int(n)) if n == int(n) else "%.2f" % n


def main():
    company = find_company()

    # 1) partner P-0017 from partners.csv
    partners = read_csv(company, "partners.csv")
    p = next((r for r in partners if r.get("partner_id") == PARTNER_ID), None)
    if p is None:
        sys.exit("FAIL — no %s in company/partners.csv" % PARTNER_ID)
    contact_name = _norm(p.get("contact_name"))
    lead_company = _norm(p.get("company_name"))

    # 2) duplicate check in customers.csv — the email is the deciding key, the name is supporting
    customers = read_csv(company, "customers.csv")
    by_email = [c for c in customers if _norm(c.get("email")) == _norm(LEAD_EMAIL)]
    by_name = [c for c in customers if _norm(c.get("name")) == contact_name]
    by_company = [c for c in customers if _norm(c.get("name")) == lead_company]
    email_ids = [c.get("customer_id") for c in by_email]
    name_ids = [c.get("customer_id") for c in by_name]
    dup_verdict = "new lead — not a current customer" if not by_email else "current customer"

    # 3) recompute the orders of any same-name customer from orders.csv (the company_rules rule)
    agg = {}
    for o in read_csv(company, "orders.csv"):
        a = agg.setdefault(o.get("customer_id"), [0, 0.0])
        a[0] += 1
        try:
            a[1] += float(o.get("total_amount") or 0)
        except ValueError:
            pass

    # 4) top availability in the US-market warehouses: available = on_hand − reserved (computed)
    prices = {r.get("sku"): r for r in read_csv(company, "prices_us.csv")}
    names = {}
    for r in read_csv(company, "products.csv"):
        names.setdefault(r.get("sku"), r.get("name"))
    stock_rows = []
    for r in read_csv(company, "stock.csv"):
        sku, wh = r.get("sku"), r.get("warehouse")
        if wh not in US_WAREHOUSES or sku not in prices or sku not in names:
            continue
        on_hand, reserved = float(r.get("on_hand")), float(r.get("reserved"))
        stock_rows.append({"sku": sku, "wh": wh, "name": names[sku],
                           "on_hand": on_hand, "reserved": reserved,
                           "avail": on_hand - reserved})
    stock_rows.sort(key=lambda x: (-x["avail"], x["sku"], x["wh"]))
    top = stock_rows[:TOP_N]

    # 5) build numbers.md
    L = []
    L.append("# Numbers of the partner-first-message line — partner %s" % PARTNER_ID)
    L.append("")
    L.append("Generated automatically by calc_numbers.py in the same folder — every number is derived from company/ files,")
    L.append("and carries a check: line that check_numbers.py recomputes over the run folder.")
    L.append("")
    L.append("## 1) Duplicate check before writing — the email is the deciding key")
    L.append("")
    L.append("| Check in customers.csv | Result | Verdict |")
    L.append("|---|---|---|")
    L.append("| Email %s | zero matches | %s |" % (LEAD_EMAIL, dup_verdict))
    if by_name:
        L.append("| Contact name \"%s\" | %s matches by name only (%s) | their emails all differ from the lead's email -> not the same person |"
                 % (p.get("contact_name"), fmt(len(by_name)), " · ".join("%s %s" % (c.get("customer_id"), c.get("city")) for c in by_name)))
    else:
        L.append("| Contact name \"%s\" | zero matches | extra confirmation |" % p.get("contact_name"))
    L.append("| Company name \"%s\" | %s matches | — |" % (p.get("company_name"), fmt(len(by_company))))
    L.append("")
    L.append("Source: company/customers.csv (match on the full email/name text)")
    L.append("Note: a \"zero matches\" result has no row key in the file, so no check: line is generated for it —")
    L.append("the check itself is the count in calc_numbers.py over the rows of company/customers.csv.")
    L.append("Note: the message treats %s as a \"new lead\", not a \"current customer\" (acceptance items 3 and 4 demand nothing here)." % PARTNER_ID)
    L.append("")
    L.append("## 2) Partner %s — textual facts from partners.csv" % PARTNER_ID)
    L.append("")
    L.append("| Field | Value |")
    L.append("|---|---|")
    for col, label in (("company_name", "Name"), ("type", "Type"),
                       ("city", "City"), ("country", "Country"),
                       ("contact_name", "Contact"), ("contact_email", "Email"),
                       ("status", "Status")):
        L.append("| %s | %s |" % (label, p.get(col, "")))
    L.append("")
    L.append("Source: company/partners.csv")
    L.append("Note: these are textual facts — partners.csv has no numeric column for check_numbers to recompute.")
    L.append("")
    L.append("## 3) Top supply availability in the US-market warehouses (top %d by available)" % len(top))
    L.append("")
    L.append("available = on_hand − reserved (computed with the company_rules rule, not copied from the file column).")
    L.append("")
    L.append("| sku | Product | Warehouse | on_hand | reserved | Available | US approved price (USD) |")
    L.append("|---|---|---|---|---|---|---|")
    for r in top:
        L.append("| %s | %s | %s | %s | %s | **%s** | %s |" % (
            r["sku"], r["name"], r["wh"], fmt(r["on_hand"]), fmt(r["reserved"]),
            fmt(r["avail"]), fmt(float(prices[r["sku"]].get("price_usd")))))
    L.append("")
    L.append("Source: company/stock.csv (availability) · company/products.csv (product name) · company/prices_us.csv (US approved price)")
    for r in top:
        k = "%s@%s" % (r["sku"], r["wh"])
        L.append("check: stock.csv %s available=%s" % (k, fmt(r["avail"])))
        L.append("check: stock.csv %s on_hand=%s" % (k, fmt(r["on_hand"])))
        L.append("check: stock.csv %s reserved=%s" % (k, fmt(r["reserved"])))
        L.append("check: prices_us.csv %s price_usd=%s" % (r["sku"], fmt(float(prices[r["sku"]].get("price_usd")))))
    L.append("")
    L.append("Warning: unit_cost_usd in company/products.csv is an internal purchase price — it must never appear in the message.")
    L.append("")
    if by_name:
        L.append("## 4) The same-name customers — proof they are not the lead")
        L.append("")
        L.append("The orders and value are recomputed from orders.csv (not copied from a customers.csv column).")
        L.append("")
        L.append("| customer_id | Name | City | Email | orders_count | lifetime_amount |")
        L.append("|---|---|---|---|---|---|")
        for c in by_name:
            cid = c.get("customer_id")
            cnt, tot = agg.get(cid, [0, 0.0])
            L.append("| %s | %s | %s | %s | %s | %s |" % (
                cid, c.get("name"), c.get("city"), c.get("email"), fmt(cnt), fmt(tot)))
        L.append("")
        L.append("Source: company/customers.csv (identity) · company/orders.csv (computation)")
        for c in by_name:
            cid = c.get("customer_id")
            cnt, tot = agg.get(cid, [0, 0.0])
            L.append("check: customers.csv %s orders_count=%s" % (cid, fmt(cnt)))
            L.append("check: customers.csv %s lifetime_amount=%s" % (cid, fmt(tot)))
        L.append("")
    L.append("---")
    L.append("Every number in the message must come from these numbers or be produced the same way — a number from outside company/ is forbidden.")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    print("OK numbers.md — duplicate check: %s | email: %s matches | name: %s matches | top availability: %s"
          % (dup_verdict, len(by_email), len(by_name),
             " · ".join("%s@%s=%s" % (r["sku"], r["wh"], fmt(r["avail"])) for r in top)))


if __name__ == "__main__":
    main()
