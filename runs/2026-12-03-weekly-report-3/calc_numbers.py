#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers — computes the weekly-report line's numbers from company/ files — no number from your head.

It reads company/orders.csv and company/expenses.csv and compares them with company/finance/month_close.csv,
and writes numbers.md in the script's own folder: a table of numbers, and under every number a
"Source: company/<file>" line and a check line of the form:
    check: <file.csv> <key> <col>=<number>
checks/check_numbers.py recomputes that form from company/ — any number that is not derived is rejected.

Computation rules (the same rules as checks/company_rules.py):
  revenue_us_usd / revenue_uk_usd = the month's total_amount sum, each market alone,
                                    markets split by the customer's country (orders.csv + customers.csv)
  orders_count                    = the month's row count from orders.csv (all statuses)
  expenses total_usd              = the sum of the *_usd item columns (excluding total_usd) from expenses.csv

Strict rules: the US column in its own sections and the UK column in its own sections — no sum across them.
If a close cell does not respect its rule → an explicit warning and the computed value is adopted,
and the company file is not touched.
"""
import csv
import json
import os
import sys

RUN_DIR = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.join(os.path.dirname(os.path.dirname(RUN_DIR)), "company")
REPORT_MONTHS = ("2026-11", "2026-10")   # from the brief: the month + the comparison month (keys, not data values)
TOL = 0.01                                # match tolerance, same as check_numbers
SRC_FILES = ("orders.csv", "customers.csv", "expenses.csv", "finance/month_close.csv")


def load(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(v):
    """A number with no separators and no fake fractions — so a check line stays recomputable."""
    iv = int(round(v))
    return str(iv) if abs(v - iv) < TOL else ("%.2f" % v)


def country_index():
    """{customer_id: country} from customers.csv — markets split by the customer's country."""
    return {c["customer_id"]: c.get("country") for c in load("customers.csv")}


def orders_agg():
    """{month: {count, us, uk, first, last}} — the same logic as company_rules._month_agg."""
    country = country_index()
    agg = {}
    for o in load("orders.csv"):
        m = o["date"][:7]
        a = agg.setdefault(m, {"count": 0, "us": 0.0, "uk": 0.0,
                               "first": o["date"], "last": o["date"]})
        a["count"] += 1
        a["first"] = min(a["first"], o["date"])
        a["last"] = max(a["last"], o["date"])
        t = num(o["total_amount"]) or 0.0
        if country.get(o["customer_id"]) == "UK":
            a["uk"] += t
        else:
            a["us"] += t
    return agg


def expenses_agg():
    """{month: {items: {...}, computed, written}} — the total = the *_usd items excluding total_usd."""
    agg = {}
    for row in load("expenses.csv"):
        items, s = {}, 0.0
        for k, v in row.items():
            if k.endswith("_usd") and k != "total_usd":
                n = num(v)
                if n is not None:
                    items[k] = n
                    s += n
        agg[row["month"]] = {"items": items, "computed": s, "written": num(row.get("total_usd"))}
    return agg


def source_status():
    """Source-file status from index.json — any file with status old is rejected (not used)."""
    with open(os.path.join(COMPANY, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    files = index.get("files", {})
    out, bad = [], []
    for name in SRC_FILES:
        st = files.get(name, {}).get("status", "not registered")
        out.append("company/%s = %s" % (name, st))
        if st == "old":
            bad.append(name)
    return out, bad


def close_rows():
    return {r["month"]: r for r in load("finance/month_close.csv")}


def mismatch_line(month, col, written, computed):
    return ("- ⚠️ finance/month_close.csv row %s: column %s is written as %s but the recompute from "
            "orders.csv gives %s — the computed value is adopted, and the company file is not touched."
            % (month, col, fmt(written), fmt(computed)))


def main():
    o_agg = orders_agg()
    e_agg = expenses_agg()
    close = close_rows()
    status_lines, bad_files = source_status()
    if bad_files:
        sys.exit("refusal: source files with status old in index.json: %s — not used." % ", ".join(bad_files))

    L = []
    L.append("# Numbers of the weekly-report line — computed by a script from company/ files")
    L.append("")
    first = min(a["first"] for a in o_agg.values())
    last = max(a["last"] for a in o_agg.values())
    L.append("- Period (from company/orders.csv): %s ← %s" % (first, last))
    L.append("- Requested month: %s — compared against: %s." % (REPORT_MONTHS[0], REPORT_MONTHS[1]))
    L.append("- Under every number: a check line of the form `check: <file.csv> <key> <col>=<value>`, "
             "recomputed in `checks/check_numbers.py`.")
    L.append("- The US column in its own sections and the UK column in its own sections — no total mixes markets.")
    L.append("- Source-file status in company/index.json: %s." % " · ".join(status_lines))
    L.append("")

    # ---- order count (no market) ----
    L.append("## Order count")
    L.append("")
    L.append("Source: company/orders.csv · company/finance/month_close.csv")
    L.append("")
    L.append("| Month | Order count computed | Written in the close | Status |")
    L.append("|---|---:|---:|---|")
    for m in REPORT_MONTHS:
        got = o_agg[m]["count"]
        wr = num(close[m]["orders_count"])
        ok = wr is not None and abs(wr - got) < TOL
        L.append("| %s | %s | %s | %s |" % (m, fmt(got), fmt(wr) if wr is not None else "—",
                                            "match" if ok else "no match — the computed value is adopted"))
    L.append("")
    for m in REPORT_MONTHS:
        L.append("check: finance/month_close.csv %s orders_count=%s" % (m, fmt(o_agg[m]["count"])))
    L.append("")

    # ---- US-market revenue ----
    L.append("## Revenue — the US column alone")
    L.append("")
    L.append("Source: company/orders.csv · company/finance/month_close.csv")
    L.append("")
    L.append("| Month | US revenue computed | Written in the close | Status |")
    L.append("|---|---:|---:|---|")
    for m in REPORT_MONTHS:
        got = o_agg[m]["us"]
        wr = num(close[m]["revenue_us_usd"])
        ok = wr is not None and abs(wr - got) < TOL
        L.append("| %s | %s | %s | %s |" % (m, fmt(got), fmt(wr) if wr is not None else "—",
                                            "match" if ok else "no match — the computed value is adopted"))
    L.append("")
    for m in REPORT_MONTHS:
        L.append("check: finance/month_close.csv %s revenue_us_usd=%s" % (m, fmt(o_agg[m]["us"])))
    L.append("")

    # ---- UK-market revenue ----
    L.append("## Revenue — the UK column alone")
    L.append("")
    L.append("Source: company/orders.csv · company/finance/month_close.csv")
    L.append("")
    L.append("| Month | UK revenue computed | Written in the close | Status |")
    L.append("|---|---:|---:|---|")
    for m in REPORT_MONTHS:
        got = o_agg[m]["uk"]
        wr = num(close[m]["revenue_uk_usd"])
        ok = wr is not None and abs(wr - got) < TOL
        L.append("| %s | %s | %s | %s |" % (m, fmt(got), fmt(wr) if wr is not None else "—",
                                            "match" if ok else "no match — the computed value is adopted"))
    L.append("")
    for m in REPORT_MONTHS:
        L.append("check: finance/month_close.csv %s revenue_uk_usd=%s" % (m, fmt(o_agg[m]["uk"])))
    L.append("")

    # ---- expenses (US column) ----
    L.append("## Expenses — the US column alone")
    L.append("")
    L.append("Source: company/expenses.csv · company/finance/month_close.csv")
    L.append("")
    item_cols = sorted({k for m in REPORT_MONTHS for k in e_agg[m]["items"]})
    head = "| Month | " + " | ".join(item_cols) + " | Total computed | Total written | Status |"
    L.append(head)
    L.append("|---|" + "---:|" * (len(item_cols) + 3))
    for m in REPORT_MONTHS:
        e = e_agg[m]
        wr = e["written"]
        ok = wr is not None and abs(wr - e["computed"]) < TOL
        cells = "".join("| %s " % fmt(e["items"].get(c, 0.0)) for c in item_cols)
        L.append("| %s %s| %s | %s | %s |" % (
            m, cells, fmt(e["computed"]),
            fmt(wr) if wr is not None else "—",
            "match" if ok else "no match — the computed value is adopted"))
    L.append("")
    for m in REPORT_MONTHS:
        L.append("check: expenses.csv %s total_usd=%s" % (m, fmt(e_agg[m]["computed"])))
    L.append("")
    L.append("- No UK-market expenses are derived from the current company/ files: every expenses.csv column "
             "is US-market, and the expenses_uk_usd column in the close has no computation rule in "
             "checks/company_rules.py — so no UK-market expense number is derived here.")
    L.append("")

    # ---- the difference: 2026-11 vs 2026-10 ----
    new_m, old_m = REPORT_MONTHS
    d_count = o_agg[new_m]["count"] - o_agg[old_m]["count"]
    d_us = o_agg[new_m]["us"] - o_agg[old_m]["us"]
    d_uk = o_agg[new_m]["uk"] - o_agg[old_m]["uk"]
    d_exp = e_agg[new_m]["computed"] - e_agg[old_m]["computed"]
    p_new = o_agg[new_m]["us"] - e_agg[new_m]["computed"]
    p_old = o_agg[old_m]["us"] - e_agg[old_m]["computed"]
    d_p = p_new - p_old

    L.append("## The difference (%s vs %s) — each market alone" % (new_m, old_m))
    L.append("")
    L.append("Source: company/orders.csv · company/expenses.csv")
    L.append("")
    L.append("### The US column alone")
    L.append("")
    L.append("- Revenue difference: %s − %s = %s USD." % (fmt(o_agg[new_m]["us"]), fmt(o_agg[old_m]["us"]), fmt(d_us)))
    L.append("- Expenses difference: %s − %s = %s USD." % (fmt(e_agg[new_m]["computed"]), fmt(e_agg[old_m]["computed"]), fmt(d_exp)))
    L.append("- Revenue minus expenses difference: %s − %s = %s USD." % (fmt(p_new), fmt(p_old), fmt(d_p)))
    L.append("")
    L.append("Check lines of the components (the difference itself is the subtraction of the two verified numbers above):")
    L.append("check: finance/month_close.csv %s revenue_us_usd=%s" % (new_m, fmt(o_agg[new_m]["us"])))
    L.append("check: finance/month_close.csv %s revenue_us_usd=%s" % (old_m, fmt(o_agg[old_m]["us"])))
    L.append("check: expenses.csv %s total_usd=%s" % (new_m, fmt(e_agg[new_m]["computed"])))
    L.append("check: expenses.csv %s total_usd=%s" % (old_m, fmt(e_agg[old_m]["computed"])))
    L.append("")
    L.append("### The UK column alone")
    L.append("")
    L.append("- Revenue difference: %s − %s = %s USD." % (fmt(o_agg[new_m]["uk"]), fmt(o_agg[old_m]["uk"]), fmt(d_uk)))
    L.append("- Expenses: no UK-market expenses are derived (see the expenses-section note) — so there is no expenses difference for the UK column.")
    L.append("")
    L.append("Check lines of the components:")
    L.append("check: finance/month_close.csv %s revenue_uk_usd=%s" % (new_m, fmt(o_agg[new_m]["uk"])))
    L.append("check: finance/month_close.csv %s revenue_uk_usd=%s" % (old_m, fmt(o_agg[old_m]["uk"])))
    L.append("")
    L.append("### Order count (no market)")
    L.append("")
    L.append("- Difference: %s − %s = %s orders." % (fmt(o_agg[new_m]["count"]), fmt(o_agg[old_m]["count"]), fmt(d_count)))
    L.append("")
    L.append("Check lines of the components:")
    L.append("check: finance/month_close.csv %s orders_count=%s" % (new_m, fmt(o_agg[new_m]["count"])))
    L.append("check: finance/month_close.csv %s orders_count=%s" % (old_m, fmt(o_agg[old_m]["count"])))
    L.append("")

    # ---- alert: close cells that break their rule ----
    alerts = []
    for m in REPORT_MONTHS:
        if m not in o_agg:
            continue
        for col, got in (("revenue_us_usd", o_agg[m]["us"]),
                         ("revenue_uk_usd", o_agg[m]["uk"]),
                         ("orders_count", float(o_agg[m]["count"]))):
            wr = num(close[m][col])
            if wr is not None and abs(wr - got) >= TOL:
                alerts.append(mismatch_line(m, col, wr, got))
        wr_exp = num(close[m]["expenses_us_usd"])
        if wr_exp is not None and abs(wr_exp - e_agg[m]["computed"]) >= TOL:
            alerts.append(mismatch_line(m, "expenses_us_usd", wr_exp, e_agg[m]["computed"]))
    L.append("## Alert — close cells that do not respect their rule")
    L.append("")
    if alerts:
        for a in alerts:
            L.append(a)
    else:
        L.append("- No violating cells in the two report months.")
    outside = [m for m in close if m not in o_agg]
    if outside:
        L.append("- Note: months in the close outside the orders sample (%s) are not verified and no number is derived from them."
                 % ", ".join(sorted(outside)))
    L.append("")

    out_path = os.path.join(RUN_DIR, "numbers.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("OK numbers.md — %d check lines" % sum(1 for x in L if x.startswith("check:")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
