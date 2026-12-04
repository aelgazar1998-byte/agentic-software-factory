#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — numbers of the partner-first-message line for partner P-0017.

Every number is computed here from the company/ files alone — a hard-coded number is forbidden.
It writes numbers.md in its own folder, and under every number:
  a "Source: company/<file>" line + a line  check: <file.csv> <key> <col>=<number>
The format matches checks/check_numbers.py, which recomputes from company/.
Last move: the script runs check_numbers on its own output — on failure it exits 1.
"""
import csv
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))          # runs/<folder> -> runs -> the root
COMPANY = os.path.join(ROOT, "company")
CHECK_SCRIPT = os.path.join(ROOT, "checks", "check_numbers.py")
PARTNER_ID = "P-0017"

# warehouse code -> country (the partner is marketed to in its own country only)
WAREHOUSE_COUNTRY = {"CAI": "US", "ALX": "US", "RIY": "UK"}
TOP_STOCK = 3


def load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(n):
    return str(int(round(n))) if abs(n - round(n)) < 0.005 else "%.2f" % n


def wh_country(wh):
    parts = (wh or "").split("-")
    return WAREHOUSE_COUNTRY.get(parts[1]) if len(parts) > 1 else None


def main():
    checks = []          # check lines
    out = []
    out.append("# Numbers of the partner-first-message line — partner %s\n" % PARTNER_ID)
    out.append("Generated automatically by calc_numbers.py in the same folder — every number is derived from company/ files "
               "and carries a check: line that checks/check_numbers.py recomputes.\n")

    # ── 1) the partner from partners.csv ────────────────────────────────────
    partner = next((p for p in load("partners.csv") if p.get("partner_id") == PARTNER_ID), None)
    if partner is None:
        print("FAIL — no partner %s in company/partners.csv" % PARTNER_ID)
        return 1
    out.append("## 1) Partner %s — facts from partners.csv\n" % PARTNER_ID)
    out.append("| Field | Value |")
    out.append("|---|---|")
    for col, title in (("company_name", "Name"), ("type", "Type"), ("city", "City"),
                       ("country", "Country"), ("contact_name", "Contact"),
                       ("contact_email", "Email"), ("status", "Status")):
        out.append("| %s | %s |" % (title, partner.get(col, "")))
    out.append("")
    out.append("Source: company/partners.csv")
    out.append("Note: these are textual facts — partners.csv has no numeric column with a computation rule.\n")

    # ── 2) duplicate check on customers.csv (before writing) ────────────────
    customers = load("customers.csv")
    email = (partner.get("contact_email") or "").strip().lower()
    name = (partner.get("contact_name") or "").strip()
    comp = (partner.get("company_name") or "").strip()
    email_hits = [c for c in customers if (c.get("email") or "").strip().lower() == email]
    name_hits = [c for c in customers if (c.get("name") or "").strip() == name]
    comp_hits = [c for c in customers if (c.get("name") or "").strip() == comp]

    # totals per customer from orders.csv with the same company_rules rule (count + sum of total_amount)
    cust_orders = {}
    for o in load("orders.csv"):
        a = cust_orders.setdefault(o.get("customer_id"), [0, 0.0])
        a[0] += 1
        a[1] += num(o.get("total_amount")) or 0.0

    out.append("## 2) Duplicate check before writing — on customers.csv\n")
    out.append("| Check | Result | Verdict |")
    out.append("|---|---|---|")
    verdict = "current customer" if email_hits else "new lead — not a current customer"
    out.append("| Email %s | %d matches | **%s** |" % (email, len(email_hits), verdict))
    out.append("| Contact name \"%s\" | %d matches by name | %s |"
               % (name, len(name_hits),
                  "their emails differ from the lead's email -> not the same person"
                  if name_hits and not email_hits else ("—" if not name_hits else "see below")))
    out.append("| Company name \"%s\" | %d matches | %s |" % (comp, len(comp_hits), "—" if not comp_hits else "see below"))
    out.append("")
    out.append("Source: company/customers.csv (match on the full email/name text)")
    out.append("Note: a \"zero matches\" result is a count over rows with no row key — it gets no check: line; "
               "the message treats the lead as a \"%s\".\n" % verdict)

    # ── 3) the same-name customers — proof they are not the lead ────────────
    same_name = [c for c in name_hits if (c.get("email") or "").strip().lower() != email]
    if same_name:
        out.append("## 3) The same-name customers — their orders recomputed from orders.csv\n")
        out.append("| customer_id | Name | City | Email | orders_count | lifetime_amount |")
        out.append("|---|---|---|---|---|---|")
        for c in same_name:
            cid = c.get("customer_id")
            cnt, total = cust_orders.get(cid, [0, 0.0])
            out.append("| %s | %s | %s | %s | %d | %s |"
                       % (cid, c.get("name"), c.get("city"), c.get("email"), cnt, fmt(total)))
            checks.append("check: customers.csv %s orders_count=%d" % (cid, cnt))
            checks.append("check: customers.csv %s lifetime_amount=%s" % (cid, fmt(total)))
        out.append("")
        out.append("Source: company/customers.csv (identity) · company/orders.csv (computation)\n")

    # ── 4) top supply availability in the partner-country warehouses ────────
    us_prices = {}
    for p in load("prices_us.csv"):
        sku, price, valid = p.get("sku"), num(p.get("price_usd")), p.get("valid_from") or ""
        if sku and price is not None:
            cur = us_prices.get(sku)
            if cur is None or valid >= cur[1]:
                us_prices[sku] = (price, valid)
    products = {p.get("sku"): p.get("name", "") for p in load("products.csv")}

    rows = []
    for s in load("stock.csv"):
        if wh_country(s.get("warehouse")) != partner.get("country"):
            continue
        sku = s.get("sku")
        price = us_prices.get(sku)
        if price is None:
            continue                                    # without an approved price in the US market there is no offer
        on_hand, reserved = num(s.get("on_hand")), num(s.get("reserved"))
        if on_hand is None or reserved is None:
            continue
        rows.append((on_hand - reserved, sku, s.get("warehouse"), on_hand, reserved, price[0]))
    rows.sort(key=lambda r: (-r[0], r[1]))

    sec = 4 if same_name else 3
    out.append("## %d) Top supply availability in %s warehouses (top %d by available)\n"
               % (sec, "the US market" if partner.get("country") == "US" else partner.get("country"), TOP_STOCK))
    out.append("available = on_hand − reserved (the rule of checks/company_rules.py — computed, not copied). "
               "The unit_cost_usd purchase price in products.csv is internal — **it must never appear in the message**.\n")
    out.append("| sku | Product | Warehouse | on_hand | reserved | Available | Approved price (USD) |")
    out.append("|---|---|---|---|---|---|---|")
    for avail, sku, wh, on_hand, reserved, price in rows[:TOP_STOCK]:
        out.append("| %s | %s | %s | %s | %s | **%s** | %s |"
                   % (sku, products.get(sku, ""), wh, fmt(on_hand), fmt(reserved), fmt(avail), fmt(price)))
        key = "%s@%s" % (sku, wh)
        checks.append("check: stock.csv %s available=%s" % (key, fmt(avail)))
        checks.append("check: stock.csv %s on_hand=%s" % (key, fmt(on_hand)))
        checks.append("check: stock.csv %s reserved=%s" % (key, fmt(reserved)))
        checks.append("check: prices_us.csv %s price_usd=%s" % (sku, fmt(price)))
    out.append("")
    out.append("Source: company/stock.csv (availability) · company/products.csv (name) · company/prices_us.csv (price)\n")

    # a summary ready for the writer
    out.append("---")
    out.append("Every number in the message must come from these numbers or be produced the same way — a number from outside company/ is forbidden. "
               "The check: lines above are copied into the output as-is.")

    path = os.path.join(HERE, "numbers.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
        if checks:
            f.write("\n" + "\n".join(checks) + "\n")

    # check lines under the table only — not enough for the check? No — the checker picks them up from the whole file.
    print("done — numbers.md written in the run folder (%d check lines)." % len(checks))

    # self-check: the official checker recomputes over the output
    r = subprocess.run([sys.executable, CHECK_SCRIPT, path], capture_output=True, text=True)
    sys.stdout.write(r.stdout + r.stderr)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
