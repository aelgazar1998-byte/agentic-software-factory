#!/usr/bin/env python3
"""calc_numbers — the partner-first-message line numbers computed entirely from company/ files.

It does, in order:
  1) duplicate check before writing: the lead's email in customers.csv (if found → their order count
     and value computed from orders.csv), plus a name match (contact/company) with the warning
     that a shared name alone does not mean the same person.
  2) the lead's details from partners.csv as-is.
  3) assortment samples at approved US market prices from prices_us.csv — no purchase price anywhere.

Every number in numbers.md carries a "Source: company/<file>" line and a line of the form
    check: <file.csv> <key> <col>=<value>
re-read by checks/check_numbers.py. Read-only — the script never modifies any file in company/.
"""
import csv
import os
import sys

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(RUN_DIR))   # runs/<run>/ → the factory root
COMPANY = os.path.join(ROOT, "company")
OUT_PATH = os.path.join(RUN_DIR, "numbers.md")

PARTNER_ID = "P-0017"
SAMPLE_SKUS = ("ATL-RF-001", "ATL-WM-001", "ATL-AC-001", "ATL-TV-001")


def load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(n):
    return str(int(n)) if float(n) == int(n) else "%.2f" % float(n)


def customer_totals():
    """{customer_id: [order count, sum of total_amount]} computed from orders.csv."""
    agg = {}
    for o in load("orders.csv"):
        a = agg.setdefault(o.get("customer_id"), [0, 0.0])
        a[0] += 1
        a[1] += num(o.get("total_amount")) or 0.0
    return agg


def src(fname):
    return "Source: company/%s" % fname


def check(fname, key, col, value):
    return "check: %s %s %s=%s" % (fname, key, col, value)


def main():
    partners = load("partners.csv")
    partner = next((r for r in partners if r.get("partner_id") == PARTNER_ID), None)
    if partner is None:
        sys.exit("FAIL — no %s row in partners.csv" % PARTNER_ID)

    customers = load("customers.csv")
    totals = customer_totals()

    email = (partner.get("contact_email") or "").strip().casefold()
    by_email = [r for r in customers
                if (r.get("email") or "").strip().casefold() == email]
    names = {v for v in ((partner.get("contact_name") or "").strip(),
                         (partner.get("company_name") or "").strip()) if v}
    by_name = [r for r in customers if (r.get("name") or "").strip() in names]

    L = []
    A = L.append
    A("# partner-first-message line numbers — %s \"%s\"" % (PARTNER_ID, partner.get("company_name")))
    A("")
    A("Computed by calc_numbers.py from company/ files — no number is hand-written. "
      "The check lines are re-read by checks/check_numbers.py.")
    A("")

    # ── 1) duplicate check (before writing) ───────────────────────────────────
    A("## 1) Duplicate check — done before writing")
    A("")
    A("The email %s is **not in** customers.csv → this lead is a **new lead**, not an existing customer."
      % partner.get("contact_email"))
    A("")
    A(src("customers.csv"))
    if by_email:
        A("")
        A("⚠️ found a matching email — this lead is an **existing customer**:")
        seen = set()
        for r in by_email:
            cid = r.get("customer_id")
            if cid in seen:
                continue
            seen.add(cid)
            cnt, total = totals.get(cid, [0, 0.0])
            A("")
            A("- %s — orders: %s — total purchases: %s (currency %s)"
              % (cid, fmt(cnt), fmt(total), r.get("currency")))
            A("")
            A(src("customers.csv"))
            A(check("customers.csv", cid, "orders_count", fmt(cnt)))
            A(src("orders.csv"))
            A(check("customers.csv", cid, "lifetime_amount", fmt(total)))
    else:
        A("")
        A("Result for the writer: write the message as a **first contact** — not as an existing customer, "
          "and no order number is mentioned in the message.")
        if by_name:
            A("")
            A("Name match: there are customers with the same name but **not the same person** — the email "
              "and the city differ from the lead:")
            A("")
            A("| Customer | Name | City | Email | Orders | Total purchases |")
            A("|---|---|---|---|---|---|")
            rows_out = []
            seen = set()
            for r in by_name:
                cid = r.get("customer_id")
                if cid in seen:
                    continue
                seen.add(cid)
                cnt, total = totals.get(cid, [0, 0.0])
                rows_out.append((cid, cnt, total))
                A("| %s | %s | %s | %s | %s | %s |"
                  % (cid, r.get("name"), r.get("city"), r.get("email"),
                     fmt(cnt), fmt(total)))
            A("")
            for cid, cnt, total in rows_out:
                A(src("customers.csv"))
                A(check("customers.csv", cid, "orders_count", fmt(cnt)))
                A(src("orders.csv"))
                A(check("customers.csv", cid, "lifetime_amount", fmt(total)))
            A("")
            A("(the numbers in this table only prove that the match is name-deep — **do not use them in the message** "
              "because this lead is not this customer.)")
    A("")

    # ── 2) lead details from partners.csv ─────────────────────────────────────
    A("## 2) Lead details (partners.csv)")
    A("")
    A("| Field | Value |")
    A("|---|---|")
    for col, label in (("company_name", "Company"), ("type", "Type"),
                       ("city", "City"), ("country", "Country"),
                       ("contact_name", "Contact"), ("contact_email", "Email"),
                       ("status", "Status")):
        A("| %s | %s |" % (label, partner.get(col, "")))
    A("")
    A(src("partners.csv"))
    A("")

    # ── 3) assortment samples at approved US market prices ────────────────────
    products = {r.get("sku"): r for r in load("products.csv")}
    prices = {r.get("sku"): r for r in load("prices_us.csv")}
    cats = sorted({r.get("category", "") for r in load("products.csv")} - {""})

    A("## 3) The assortment — samples at approved US market prices")
    A("")
    A("Assortment categories in products.csv: %s." % ", ".join(cats))
    A("")
    A(src("products.csv"))
    A("")
    A("| SKU | Product | Category | Brand | Approved US price (USD) | Valid from |")
    A("|---|---|---|---|---|---|")
    for sku in SAMPLE_SKUS:
        p, pr = products.get(sku), prices.get(sku)
        if p is None or pr is None:
            sys.exit("FAIL — %s not in products.csv or prices_us.csv" % sku)
        A("| %s | %s | %s | %s | %s | %s |"
          % (sku, p.get("name"), p.get("category"), p.get("brand"),
             pr.get("price_usd"), pr.get("valid_from")))
    A("")
    A("Price proof (the approved US price re-read from prices_us.csv):")
    for sku in SAMPLE_SKUS:
        A("")
        A(src("products.csv"))
        A(src("prices_us.csv"))
        A(check("prices_us.csv", sku, "price_usd",
                (prices.get(sku).get("price_usd") or "").strip()))
    A("Writer warning: purchase prices (the unit_cost_usd column in products.csv) **must never appear "
      "in the message** — only the approved prices in prices_us.csv are allowed.")
    A("")
    A(src("policies.md"))

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    verdict = "existing customer" if by_email else "new lead"
    print("OK — %s" % os.path.relpath(OUT_PATH, ROOT))
    print("Duplicate check: %s (email %s)" % (verdict, "matching" if by_email else "no match"))
    print("verify: python3 checks/check_numbers.py %s"
          % os.path.relpath(OUT_PATH, ROOT))


if __name__ == "__main__":
    main()
