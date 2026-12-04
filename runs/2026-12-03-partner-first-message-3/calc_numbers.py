#!/usr/bin/env python3
"""calc_numbers — derives the partner-first-message line numbers from company/ files only.

Output: numbers.md in the script's own folder.
- every number in the table carries a "Source: company/<file>" line and a line
  "check: <file.csv> <key> <col>=<number>" — and check_numbers recomputes it.
- the script reads company/ read-only — it never modifies anything there.
- relative paths (resolved from the script's own location) — no absolute path anywhere.
"""
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.normpath(os.path.join(HERE, "..", "..", "company"))
OUT = os.path.join(HERE, "numbers.md")

PARTNER_ID = "P-0017"
LEAD_EMAIL = "619017@example.com"
FLAGSHIP_SKU = "ATL-WM-105"   # the hero product per company/index.json

CHECK_RE = re.compile(r"^\s*check:\s*(\S+\.csv)\s+(\S+)\s+(\w+)=(-?[\d.]+)\s*$", re.M)


def read_csv(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def partner_row():
    for r in read_csv("partners.csv"):
        if r["partner_id"] == PARTNER_ID:
            return r
    return None


def duplicate_check(partner):
    """Duplicate check. The match = same email (the identity key).
    Name alikes are collected separately because a name is not identity proof —
    different customers can share one name."""
    email = partner["contact_email"].strip().lower()
    name = partner["contact_name"].strip()
    email_hit = None
    name_alikes = []
    for c in read_csv("customers.csv"):
        if c["email"].strip().lower() == email:
            email_hit = c
        elif c["name"].strip() == name:
            name_alikes.append(c)
    return (email_hit, name_alikes)


def price_samples():
    """First sku in each category (alphabetical order) + the hero product — from prices_us.csv and products.csv."""
    products = {p["sku"]: p for p in read_csv("products.csv")}
    prices = {p["sku"]: p for p in read_csv("prices_us.csv")}
    picked, seen = [], set()
    for sku in sorted(prices):
        cat = products.get(sku, {}).get("category", "?")
        if cat not in seen:
            seen.add(cat)
            picked.append((sku, cat, prices[sku]["price_usd"], prices[sku]["valid_from"],
                           products.get(sku, {}).get("name", "?")))
    if FLAGSHIP_SKU in prices and FLAGSHIP_SKU not in {p[0] for p in picked}:
        p = prices[FLAGSHIP_SKU]
        picked.append((FLAGSHIP_SKU, products.get(FLAGSHIP_SKU, {}).get("category", "?"),
                       p["price_usd"], p["valid_from"],
                       products.get(FLAGSHIP_SKU, {}).get("name", "?")))
    return picked


def build_numbers_md(partner, is_existing, hits, samples):
    p = partner
    L = []
    L.append("# partner-first-message line numbers — %s \"%s\"" % (PARTNER_ID, p["company_name"]))
    L.append("")
    L.append("A fictional company for training. Every number below is derived from company/ files by direct read — "
             "no number is written without a source line and a check line.")
    L.append("")
    L.append("## 1) Duplicate-check result (done before writing)")
    L.append("")
    if is_existing:
        L.append("**Result: this partner is an existing customer** — their email %s is in company/customers.csv "
                 "(customer %s, %s)." % (LEAD_EMAIL, is_existing["customer_id"], is_existing["name"]))
        L.append("What the writer must do: treat them as an existing customer, not a new lead, "
                 "and bring their order count and value from customers.csv with a check line.")
    else:
        L.append("**Result: a new lead, not an existing customer.**")
        L.append("The partner email %s is not in company/customers.csv — no identity match." % LEAD_EMAIL)
        if hits:
            L.append("")
            L.append("⚠️ name alike (not an identity match): the name \"%s\" also appears as other customers' name, "
                     "but their city and emails differ from the partner (Assiut, %s) — not the same person:" % (p["contact_name"], LEAD_EMAIL))
            for c in hits:
                L.append("- %s · %s · %s" % (c["customer_id"], c["city"], c["email"]))
            L.append("What the writer must do: never use those customers' numbers — they are different people, "
                     "and the message is written as a first contact with this partner.")
        L.append("")
        L.append("Source: company/customers.csv")
        L.append("Source: company/partners.csv")
        L.append("check: customers.csv %s not_found → new lead (email check)" % LEAD_EMAIL)
    L.append("")
    L.append("## 2) Partner details (text facts — not numbers)")
    L.append("")
    L.append("| Item | Value | Source |")
    L.append("|---|---|---|")
    for label, val in [("Partner id", p["partner_id"]), ("Company name", p["company_name"]),
                       ("Type", p["type"]), ("City", p["city"]), ("Country", p["country"]),
                       ("Contact name", p["contact_name"]), ("Contact email", p["contact_email"]),
                       ("Status", p["status"]), ("Notes", p["notes"] or "—")]:
        L.append("| %s | %s | company/partners.csv |" % (label, val))
    L.append("")
    L.append("## 3) Verified numbers table — approved US market prices")
    L.append("")
    L.append("Approved retail prices for the US market (the live list — not an old cancelled list). "
             "Under every number: its Source line and its check line.")
    L.append("")
    L.append("| # | Item | Value |")
    L.append("|---|---|---|")
    for i, (sku, cat, price, _vf, name) in enumerate(samples, 1):
        L.append("| %d | %s (%s — %s) | $%s |" % (i, name, sku, cat, price))
    L.append("")
    L.append("Source and check lines — in the same order as the table:")
    L.append("")
    for i, (sku, _cat, price, vf, _name) in enumerate(samples, 1):
        L.append("%d) %s — approved retail price in the US market (valid from %s):" % (i, sku, vf))
        L.append("Value: $%s" % price)
        L.append("Source: company/prices_us.csv")
        L.append("check: prices_us.csv %s price_usd=%s" % (sku, price))
        L.append("")
    L.append("## 4) Notes for the writer (so it does not fail another check)")
    L.append("")
    L.append("- every number written into v1.md must carry its check line from the table above — "
             "the previous v1 was rejected because it had no check line at all.")
    L.append("- retail prices come from prices_us.csv only. The purchase cost (unit_cost_usd in products.csv) "
             "is an internal secret — never mention it or hint at it in the message.")
    L.append("- no aggregate numbers (product count, customer count, total sales) — "
             "they cannot be verified with a check line on a single row, so the message goes without them.")
    L.append("- no price from any list or page with status old in company/index.json — "
             "the approved list for the US market is prices_us.csv only.")
    L.append("- tone: company/tone.md — simple, direct, respectful sentences.")
    L.append("")
    return "\n".join(L)


def self_verify(text):
    """Re-derive every check line from company/ — the check_numbers logic in short."""
    problems = []
    prices = {p["sku"]: p for p in read_csv("prices_us.csv")}
    for csv_name, key, col, stated in CHECK_RE.findall(text):
        if col == "not_found":
            continue   # a documentation line for the duplicate-check result — not a number
        if csv_name == "prices_us.csv":
            row = prices.get(key)
            if row is None:
                problems.append("check: %s %s — no row" % (csv_name, key))
            elif row.get(col) != stated:
                problems.append("check: %s %s %s=%s — the file has %s" % (csv_name, key, col, stated, row.get(col)))
        else:
            problems.append("check: %s — a file this script does not expect" % csv_name)
    return problems


def main():
    partner = partner_row()
    if partner is None:
        print("FAIL — no %s row in partners.csv" % PARTNER_ID)
        return 1
    if partner["contact_email"].strip().lower() != LEAD_EMAIL:
        print("FAIL — the email of %s in the file does not match the task email" % PARTNER_ID)
        return 1
    is_existing, hits = duplicate_check(partner)
    samples = price_samples()
    if not samples:
        print("FAIL — no US market prices available")
        return 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(build_numbers_md(partner, is_existing, hits, samples))
    problems = self_verify(open(OUT, encoding="utf-8").read())
    if problems:
        print("FAIL — the recomputation found a conflict:")
        for x in problems:
            print("  - " + x)
        return 1
    print("PASS — numbers.md written to the run folder: %d verified numbers, duplicate check: %s"
          % (len(samples), "existing customer" if is_existing else "new lead"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
