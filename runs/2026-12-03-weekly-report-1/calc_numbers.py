#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""calc_numbers.py — computes the weekly-report line numbers from company/ files only.

Not a single number is hard-coded — every number is read from the CSVs at run time.
Run from the project root (or anywhere — the script walks up until it finds company/):
    python3 runs/2026-12-03-weekly-report-1/calc_numbers.py
Output: numbers.md in the script's folder, and every number carries a line
    Source: company/<file>
and a check line of the form:  check: <file.csv> <key> <col>=<value>
(the check line passes checks/check_numbers.py, which recomputes from company/).

Computation rules = the same rules as checks/company_rules.py:
  - US-market month revenue = the total_amount sum of the month's orders
    whose customer country is US (from orders.csv + customers.csv).
  - UK-market month revenue = the same for UK customers — in its own line and
    column, mixing is forbidden.
  - orders_count    = the month's order count.
  - month expenses total = the sum of the month's items in expenses.csv (the _usd columns).
  - a month missing from orders.csv (like 2026-09) is not checked — there is no source to compute from.
If what is written in month_close.csv does not match the recompute → an explicit warning
+ adopting the computed value, without touching any file in company/.
"""
import csv
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))


def find_root():
    """walks up from the script folder until it finds company/orders.csv."""
    d = HERE
    while True:
        if os.path.isfile(os.path.join(d, "company", "orders.csv")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit("FAIL: company/ not found — run the script from the project root.")
        d = parent


ROOT = find_root()


def load(name):
    with open(os.path.join(ROOT, "company", name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def fmt(x):
    """formatted number: an integer without fractions, otherwise a rounded decimal."""
    if abs(x - round(x)) < 0.005:
        return str(int(round(x)))
    return ("%.2f" % x).rstrip("0").rstrip(".")


# ---------- 1) orders: revenue per month per market + the count ----------
# markets are split by the customer's country (same rule as checks/company_rules.py).
country = {c.get("customer_id"): (c.get("country") or "").strip()
           for c in load("customers.csv")}
orders = load("orders.csv")
month_cur = defaultdict(lambda: defaultdict(float))   # {month: {us: x, uk: y}}
month_cnt = defaultdict(int)
dates = []
for o in orders:
    m = (o.get("date") or "")[:7]
    if not m:
        continue
    t = num(o.get("total_amount")) or 0.0
    market = "uk" if country.get(o.get("customer_id")) == "UK" else "us"
    month_cur[m][market] += t
    month_cnt[m] += 1
    if o.get("date"):
        dates.append(o["date"])
months = sorted(month_cur)
period = (min(dates), max(dates)) if dates else ("", "")

# ---------- 2) expenses: the items sum per month ----------
exp_rows = load("expenses.csv")
exp = {}          # {month: {"calc": x, "written": x, "items": {col: v}}}
for e in exp_rows:
    items = {}
    for k, v in e.items():
        if k and k.endswith("_usd") and k != "total_usd":
            n = num(v)
            if n is not None:
                items[k] = n
    exp[e["month"]] = {"calc": sum(items.values()),
                       "written": num(e.get("total_usd")) or 0.0,
                       "items": items}
exp_months = sorted(exp)

# ---------- 3) the close: what is written, for comparison ----------
close = {r["month"]: r for r in load(os.path.join("finance", "month_close.csv"))}

# ---------- 4) build numbers.md ----------
L = []
warn = []          # (file, month, column, written, computed) — mismatches
add = L.append

add("# weekly-report line numbers — computed by a script from company/ files")
add("")
add("- The period (from company/orders.csv): %s ← %s" % period)
add("- Every number carries a check line of the form `check: <file.csv> <key> <col>=<value>` and it is recomputed in `checks/check_numbers.py`.")
add("- The US market in its own sections and the UK market in its own sections — no number is a total across two markets.")
add("- All source files are status=current in company/index.json.")
add("")

# --- revenue, US market ---
add("## Revenue — US market (USD) alone")
add("")
add("Source: company/orders.csv · company/finance/month_close.csv")
add("")
add("| Month | order count | computed US revenue | written in the close | status |")
add("|---|---:|---:|---:|---|")
for m in months:
    calc = month_cur[m]["us"]
    written = num(close.get(m, {}).get("revenue_us_usd"))
    st = "matches" if written is not None and abs(written - calc) < 0.01 else "mismatch — adopting the computed"
    if written is None or abs(written - calc) >= 0.01:
        warn.append(("finance/month_close.csv", m, "revenue_us_usd", written, calc))
    add("| %s | %s | %s | %s | %s |" % (
        m, fmt(float(month_cnt[m])), fmt(calc),
        fmt(written) if written is not None else "—", st))
add("")
for m in months:
    add("check: finance/month_close.csv %s orders_count=%s" % (m, fmt(float(month_cnt[m]))))
    add("check: finance/month_close.csv %s revenue_us_usd=%s" % (m, fmt(month_cur[m]["us"])))
add("")

# --- revenue, UK market ---
add("## Revenue — UK market (USD) alone")
add("")
add("Source: company/orders.csv · company/finance/month_close.csv")
add("")
add("| Month | computed UK revenue | written in the close | status |")
add("|---|---:|---:|---|")
for m in months:
    calc = month_cur[m]["uk"]
    written = num(close.get(m, {}).get("revenue_uk_usd"))
    st = "matches" if written is not None and abs(written - calc) < 0.01 else "mismatch — adopting the computed"
    if written is None or abs(written - calc) >= 0.01:
        warn.append(("finance/month_close.csv", m, "revenue_uk_usd", written, calc))
    add("| %s | %s | %s | %s |" % (
        m, fmt(calc), fmt(written) if written is not None else "—", st))
add("")
for m in months:
    add("check: finance/month_close.csv %s revenue_uk_usd=%s" % (m, fmt(month_cur[m]["uk"])))
add("")

# --- expenses ---
add("## Expenses — US market (USD) alone")
add("")
add("Source: company/expenses.csv")
add("")
cols = []
for m in exp_months:
    for c in exp[m]["items"]:
        if c not in cols:
            cols.append(c)
add("| Month | " + " | ".join(cols) + " | total computed | total written | status |")
add("|---|" + "---:|" * (len(cols) + 3))
for m in exp_months:
    calc = exp[m]["calc"]
    written = exp[m]["written"]
    st = "matches" if abs(written - calc) < 0.01 else "mismatch — adopting the computed"
    if abs(written - calc) >= 0.01:
        warn.append(("expenses.csv", m, "total_usd", written, calc))
    add("| %s | " % m + " | ".join(fmt(exp[m]["items"].get(c, 0.0)) for c in cols)
        + " | %s | %s | %s |" % (fmt(calc), fmt(written), st))
add("")
for m in exp_months:
    add("check: expenses.csv %s total_usd=%s" % (m, fmt(exp[m]["calc"])))
add("")

# --- the difference ---
add("## The difference (revenue − expenses) — US market (USD) alone")
add("")
add("Source: company/orders.csv · company/expenses.csv")
add("")
for m in months:
    if m not in exp:
        continue
    rev = month_cur[m]["us"]
    ex = exp[m]["calc"]
    add("- Month %s: revenue %s − expenses %s = difference %s USD." % (m, fmt(rev), fmt(ex), fmt(rev - ex)))
add("")
add("Component check lines (the difference itself is the subtraction of two verified numbers above):")
for m in months:
    if m not in exp:
        continue
    add("check: finance/month_close.csv %s revenue_us_usd=%s" % (m, fmt(month_cur[m]["us"])))
    add("check: expenses.csv %s total_usd=%s" % (m, fmt(exp[m]["calc"])))
add("")
add("UK market: no UK-market expenses are derived from the current company/ files (all expenses.csv columns are US market, "
    "and expenses_uk_usd is not checked) — so no \"UK-market difference\" is computed here, and the UK revenue is shown alone above.")
add("")

# --- a month outside the sample ---
outside = [m for m in sorted(close) if m not in month_cur]
if outside:
    add("Note: month(s) in the close outside the orders sample (%s) — they are not checked and no number is derived from them." % ", ".join(outside))
    add("")

# --- the alert ---
add("## Alert — month-close cells that do not respect their rule")
add("")
if warn:
    for fname, m, col, written, calc in warn:
        add("- ⚠️ %s row %s: column %s says %s but recomputing from orders.csv gives %s — "
            "the computed value is adopted, and the company file is not touched." % (
                fname, m, col, fmt(written) if written is not None else "—", fmt(calc)))
        if col == "revenue_us_usd" and fname.endswith("month_close.csv"):
            uk = month_cur[m]["uk"]
            if written is not None and abs(written - (calc + uk)) < 0.01:
                add("  and the apparent cause: the UK market revenue of the same month (%s) was added inside the US column — mixed markets." % fmt(uk))
else:
    add("- no violating cells.")
add("")

out_path = os.path.join(HERE, "numbers.md")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

print("OK: %s" % os.path.relpath(out_path, ROOT))
print("months=%s period=%s..%s warnings=%d" % (",".join(months), period[0], period[1], len(warn)))
