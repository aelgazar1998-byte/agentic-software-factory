#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — numbers for the partner-first-message line, partner P-0017, all derived from company/ files.

Writes numbers.md in its own folder: under every number a "Source: company/<file>" line
and a line of the form  check: <file.csv> <key> <column>=<value>  — and check_numbers recomputes it.
No number from the code's head: every value is read from the CSV at runtime.
"""
import csv
import os
import sys

PARTNER_ID = "P-0017"
RUN_DIR = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.normpath(os.path.join(RUN_DIR, "..", "..", "company"))

PRICE_FILE = {"US": "prices_us.csv", "UK": "prices_uk.csv"}


def load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def number_block(title, value_label, value_txt, source, check_line=None):
    """One number block: a small table + the source line + the check line (if the number can be recomputed)."""
    out = ["### %s" % title, "",
           "| Number | Value |",
           "|---|---|",
           "| %s | %s |" % (value_label, value_txt), "",
           "Source: %s" % source]
    if check_line:
        out.append(check_line)
    out.append("")
    return out


def main():
    lines = ["# partner-first-message numbers — partner %s" % PARTNER_ID, "",
             "Every number here is script-generated from company/ files — no hand-written number.", ""]

    # ---- partner data from partners.csv (descriptive facts — not computed numbers)
    partners = load("partners.csv")
    p = next((r for r in partners if r["partner_id"] == PARTNER_ID), None)
    if p is None:
        sys.exit("no partner %s in company/partners.csv" % PARTNER_ID)
    lines += ["## Partner data", "",
              "| Field | Value |",
              "|---|---|",
              "| Name | %s |" % p["company_name"],
              "| Type | %s |" % p["type"],
              "| City / Country | %s / %s |" % (p["city"], p["country"]),
              "| Contact | %s |" % p["contact_name"],
              "| Status | %s |" % p["status"], "",
              "Source: company/partners.csv", ""]

    # ---- duplicate check: the email or the name in customers.csv?
    email = p["contact_email"].strip()
    name = p["company_name"].strip()
    custs = load("customers.csv")
    hit = next((c for c in custs
                if c["email"].strip().lower() == email.lower()
                or c["name"].strip() == name), None)
    lines += ["## Duplicate check", ""]
    if hit:
        # existing customer → order count and total value from orders.csv
        # (same rule as customers.csv: orders_count / lifetime_amount in company_rules)
        agg = {}
        for o in load("orders.csv"):
            a = agg.setdefault(o["customer_id"], [0, 0.0])
            a[0] += 1
            a[1] += float(o["total_amount"])
        cnt, total = agg.get(hit["customer_id"], [0, 0.0])
        lines += ["Result: **existing customer** (%s) — the message is written as an existing customer, not a lead." % hit["customer_id"], ""]
        lines += number_block(
            "Orders of the existing customer",
            "Order count", "%d" % cnt,
            "company/customers.csv + company/orders.csv",
            "check: customers.csv %s orders_count=%d" % (hit["customer_id"], cnt))
        lines += number_block(
            "Historical value of the customer",
            "Total purchases (USD)" if hit["currency"] == "USD" else "Total purchases",
            "%.2f" % total,
            "company/customers.csv + company/orders.csv",
            "check: customers.csv %s lifetime_amount=%.2f" % (hit["customer_id"], total))
    else:
        lines += ["Result: **new lead** — the email `%s` and the name \"%s\" are not in customers.csv."
                  % (email, name), "",
                  "Source: company/partners.csv (email and name) · company/customers.csv (the search)", ""]

    # ---- approved market prices — mechanical model: the first SKU in alphabetical order in each category
    market = p["country"].strip()
    price_file = PRICE_FILE.get(market)
    if price_file:
        prods = load("products.csv")
        by_sku = {r["sku"]: r for r in prods}
        prices = {r["sku"]: r for r in load(price_file)}
        by_cat = {}
        for sku in sorted(prices):
            row = by_sku.get(sku)
            if row:
                by_cat.setdefault(row["category"], []).append(sku)
        lines += ["## Approved prices for the %s market — model: the first SKU per category (mechanical pick by alphabetical order)"
                  % ("US" if market == "US" else "UK"), ""]
        col = "price_usd"
        for cat in sorted(by_cat):
            sku = by_cat[cat][0]
            price = float(prices[sku][col])
            lines += number_block(
                "Approved price — %s (%s)" % (by_sku[sku]["name"], sku),
                "Price (USD)",
                "%.0f" % price,
                "company/%s" % price_file,
                "check: %s %s %s=%.0f" % (price_file, sku, col, price))
    else:
        sys.exit("partner country %s has no known price file" % market)

    out_path = os.path.join(RUN_DIR, "numbers.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("OK numbers.md -> %s" % os.path.relpath(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
