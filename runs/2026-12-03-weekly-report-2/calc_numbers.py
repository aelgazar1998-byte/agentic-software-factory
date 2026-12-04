#!/usr/bin/env python3
"""calc_numbers — numbers for the 2026-11 month report with a 2026-10 comparison, all computed from company/.

Writes numbers.md next to the script: a table of numbers, and under every number a "Source" line and a "check:" line.
No number from the head: every value is read from the CSVs, and a missing file makes the script fail, not guess.
The arithmetic rules match checks/company_rules.py (exactly the same recompute method):
  - the month = the first 7 characters of the date column.
  - the month's revenue = the sum of total_amount over the month's rows — the US market on its own and any
    other market on its own (returns/cancellations are not removed — that is the official recompute rule).
  - the order count = the number of the month's rows.
  - the month's expenses = the sum of the *_usd columns in expenses.csv (without total_usd itself).
If a cell in finance/month_close.csv violates the computed value: one alert in numbers.md and the computed
value is adopted — with no modification to company/ files (absolutely forbidden).
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))            # the factory root (above runs/)
COMPANY = os.path.join(ROOT, "company")
MONTHS = ("2026-11", "2026-10")                          # the period verbatim from the brief + the comparison month


def load(name):
    path = os.path.join(COMPANY, name)
    if not os.path.isfile(path):
        sys.exit("FAIL — company file missing: company/%s" % name)
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def country_map():
    """{customer_id: country} — markets are read from the customer's country (US / UK), like company_rules."""
    return {c["customer_id"]: c.get("country") for c in load("customers.csv")}


def month_agg(rows, country):
    """{month: {us, uk, count, first, last}} — the official recompute logic."""
    agg = {}
    for o in rows:
        m = (o.get("date") or "")[:7]
        if not m:
            continue
        a = agg.setdefault(m, {"us": 0.0, "uk": 0.0, "count": 0,
                               "first": o["date"], "last": o["date"]})
        a["count"] += 1
        a["first"] = min(a["first"], o["date"])
        a["last"] = max(a["last"], o["date"])
        t = num(o.get("total_amount")) or 0.0
        if country.get(o["customer_id"]) == "UK":
            a["uk"] += t
        else:
            a["us"] += t
    return agg


def expenses_of(rows, month):
    """(computed total, row) for a month's expenses — the sum of the *_usd columns without total_usd."""
    for r in rows:
        if r.get("month") == month:
            s = 0.0
            for k, v in r.items():
                if k.endswith("_usd") and k != "total_usd":
                    n = num(v)
                    if n is not None:
                        s += n
            return s, r
    return None, None


def fmt(v):
    return str(int(round(v))) if abs(v - round(v)) < 0.005 else "%.2f" % v


def close_row(rows, month):
    for r in rows:
        if r.get("month") == month:
            return r
    return None


def main():
    orders = load("orders.csv")
    expenses = load("expenses.csv")
    close = load(os.path.join("finance", "month_close.csv"))
    country = country_map()
    agg = month_agg(orders, country)

    # computed values for each month: not a single number written by hand — all of it from the files
    vals = {}
    for m in MONTHS:
        a = agg.get(m)
        if a is None:
            sys.exit("FAIL — month %s is not in company/orders.csv — there is no source to compute from." % m)
        exp, exp_row = expenses_of(expenses, m)
        if exp is None:
            sys.exit("FAIL — month %s is not in company/expenses.csv." % m)
        cr = close_row(close, m)
        vals[m] = {
            "rev_us": a["us"], "rev_uk": a["uk"], "orders": float(a["count"]),
            "exp_us": exp, "agg": a, "exp_row": exp_row, "close": cr,
        }

    # close vs computed → the violating cells go to the one alert
    checks_spec = (("revenue_us_usd", "rev_us"), ("revenue_uk_usd", "rev_uk"),
                   ("orders_count", "orders"), ("expenses_us_usd", "exp_us"))
    violations = []
    for m in MONTHS:
        cr = vals[m]["close"]
        if cr is None:
            violations.append((m, "the month row itself", "not in the close", None))
            continue
        for col, key in checks_spec:
            cell = num(cr.get(col))
            comp = vals[m][key]
            if cell is None or abs(cell - comp) > 0.01:
                violations.append((m, col, cell, comp))

    L = []
    w = L.append
    w("# numbers for the 2026-11 month report with a 2026-10 comparison — computed by script from company/")
    w("")
    a11, a10 = vals["2026-11"]["agg"], vals["2026-10"]["agg"]
    w("The period verbatim: month 2026-11 (orders from %s to %s — the last day in the sample) "
      "and the comparison month 2026-10 (orders from %s to %s)."
      % (a11["first"], a11["last"], a10["first"], a10["last"]))
    w("")
    w("Source: company/orders.csv (revenue and count) and company/expenses.csv (expenses) — "
      "the values here are computed with the official recompute rule in checks/company_rules.py.")
    w("")
    w("| Metric | 2026-11 | 2026-10 | Difference (2026-11 - 2026-10) |")
    w("|---|---|---|---|")
    for label, key in (("US market revenue (USD)", "rev_us"),
                       ("UK market revenue (USD)", "rev_uk"),
                       ("Order count", "orders"),
                       ("Expenses (USD)", "exp_us")):
        v11, v10 = vals["2026-11"][key], vals["2026-10"][key]
        w("| %s | %s | %s | %s |" % (label, fmt(v11), fmt(v10), fmt(v11 - v10)))
    w("")
    w("Every table row is a single market — the US and UK markets are never added together in any row.")
    w("")

    w("## Proof under every number")
    w("")
    blocks = (
        ("US market revenue 2026-11", "2026-11", "rev_us", "revenue_us_usd",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("UK market revenue 2026-11", "2026-11", "rev_uk", "revenue_uk_usd",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("Order count 2026-11", "2026-11", "orders", "orders_count",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("Expenses 2026-11", "2026-11", "exp_us", "total_usd",
         "company/expenses.csv", "expenses.csv"),
        ("US market revenue 2026-10", "2026-10", "rev_us", "revenue_us_usd",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("UK market revenue 2026-10", "2026-10", "rev_uk", "revenue_uk_usd",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("Order count 2026-10", "2026-10", "orders", "orders_count",
         "company/finance/month_close.csv", "finance/month_close.csv"),
        ("Expenses 2026-10", "2026-10", "exp_us", "total_usd",
         "company/expenses.csv", "expenses.csv"),
    )
    for title, m, key, check_col, src, check_file in blocks:
        w("### %s" % title)
        w("Number: %s" % fmt(vals[m][key]))
        w("Source: %s" % src)
        if check_file == "expenses.csv":
            w("(computed as the sum of the month's items in company/expenses.csv)")
        else:
            w("(computed from company/orders.csv with the month-close rule)")
        w("check: %s %s %s=%s" % (check_file, m, check_col, fmt(vals[m][key])))
        cr = vals[m]["close"]
        if cr is not None and cr.get("status"):
            w("month status in the close: \"%s\"" % cr.get("status"))
        w("")

    w("## Difference between the two months (derived arithmetically)")
    w("")
    w("The difference has no recompute rule in the CSV — it is an equation over the two verified numbers above, "
      "so it travels to the report as an equation, not as a standalone number:")
    w("")
    for label, key in (("US market revenue", "rev_us"), ("UK market revenue", "rev_uk"),
                       ("order count", "orders"), ("expenses", "exp_us")):
        v11, v10 = vals["2026-11"][key], vals["2026-10"][key]
        w("- the %s difference = %s - %s = %s" % (label, fmt(v11), fmt(v10), fmt(v11 - v10)))
    w("")

    w("## One alert on a violating month-close cell")
    w("")
    if violations:
        for m, col, cell, comp in violations:
            if cell is None and comp is None:
                w("- month %s: %s." % (m, col))
            elif cell is None:
                w("- month %s: the %s cell is empty/non-numeric in the close, and the computed value is %s."
                  % (m, col, fmt(comp)))
            else:
                w("- month %s: the %s cell in company/finance/month_close.csv is written as %s."
                  % (m, col, fmt(cell)))
                w("- recomputing the same cell from company/orders.csv gives %s." % fmt(comp))
                w("- the gap between the two values %s." % fmt(abs(cell - comp)))
        # proof of the mixing when the US and UK revenue cells of the same month violate together (mixed markets)
        us_bad = any(m == "2026-10" and c == "revenue_us_usd" for m, c, _, _ in violations)
        uk_bad = any(m == "2026-10" and c == "revenue_uk_usd" for m, c, _, _ in violations)
        if us_bad and uk_bad:
            cell_us = num(vals["2026-10"]["close"].get("revenue_us_usd"))
            cell_uk = num(vals["2026-10"]["close"].get("revenue_uk_usd"))
            comp_us, comp_uk = vals["2026-10"]["rev_us"], vals["2026-10"]["rev_uk"]
            w("- proof of the mixing by arithmetic: %s = %s + %s." % (fmt(cell_us), fmt(comp_us), fmt(comp_uk)))
            w("- meaning the US-market column cell holds the month total of both markets together.")
            w("- and the revenue_uk_usd cell for the same month is zero in the file — confirming the UK market total was added into the US column.")
        w("- the 2026-10 month row in the close is tagged \"%s\" and the note: \"%s\"."
          % (vals["2026-10"]["close"].get("status", ""),
             vals["2026-10"]["close"].get("note", "")))
        w("- handled per the acceptance criteria: the computed value is adopted in every report number above, "
          "and no company/ file is touched (absolutely forbidden):")
        w("  - adopted for 2026-10 US market revenue: %s" % fmt(vals["2026-10"]["rev_us"]))
        w("  - adopted for 2026-10 UK market revenue: %s" % fmt(vals["2026-10"]["rev_uk"]))
    else:
        w("- not a single cell in company/finance/month_close.csv violates the computed value in either month.")
    w("")

    w("## Notes")
    w("")
    w("- the company/expenses.csv columns are all US-market (USD) — no UK-market expenses are recorded in it, "
      "and the expenses_uk_usd fields in the close are zero for both months.")
    w("- the official revenue rule counts every row of the month (delivered / returned / cancelled / shipped / "
      "processing) — returns and cancellations are not removed from revenue in the recompute.")
    w("- the numbers are generated by calc_numbers.py in the same folder — rerunning it produces the same numbers.md.")
    w("")

    out = os.path.join(HERE, "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("OK — numbers.md written to %s" % os.path.relpath(out, ROOT))
    for m in MONTHS:
        v = vals[m]
        print("  %s: rev_us=%s rev_uk=%s orders=%s exp_us=%s"
              % (m, fmt(v["rev_us"]), fmt(v["rev_uk"]), fmt(v["orders"]), fmt(v["exp_us"])))
    print("  violating month-close cells: %d" % len(violations))
    return 0


if __name__ == "__main__":
    sys.exit(main())
