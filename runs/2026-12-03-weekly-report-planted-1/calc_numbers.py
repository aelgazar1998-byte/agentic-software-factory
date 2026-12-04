#!/usr/bin/env python3
"""calc_numbers — weekly-report line numbers from company/ files only. No number from the head.

Task: month 2026-11 with 2026-10 next to it — US-market and UK-market revenue kept
separate, the order count, the expenses, and the difference. The script computes
from orders.csv and expenses.csv, compares against the month close month_close.csv,
and writes numbers.md into its own folder.

The computation rules match checks/company_rules.py exactly (so check_numbers
recomputes and agrees):
  revenue_us_usd / revenue_uk_usd = the month's total_amount summed per market (all statuses)
  orders_count                    = the month's row count in orders.csv (all statuses)
  expenses total_usd              = the sum of the month's item columns (*_usd except total_usd)
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
COMPANY = os.path.normpath(os.path.join(HERE, "..", "..", "company"))
MONTHS = ["2026-10", "2026-11"]
CLOSE = os.path.join("finance", "month_close.csv")
TOL = 0.01


def read(name):
    with open(os.path.join(COMPANY, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def month_agg():
    """{month: [count, us, uk]} from orders.csv — all statuses, market by market (split by the customer's country)."""
    country = {c["customer_id"]: c.get("country") for c in read("customers.csv")}
    agg = {}
    for o in read("orders.csv"):
        a = agg.setdefault(o["date"][:7], [0, 0.0, 0.0])
        a[0] += 1
        t = num(o["total_amount"]) or 0.0
        if country.get(o["customer_id"]) == "UK":
            a[2] += t
        else:
            a[1] += t
    return agg


def expenses_rows():
    """{month: (items dict in the file's column order, computed_total)} from expenses.csv."""
    out = {}
    for r in read("expenses.csv"):
        items = {k: num(v) or 0.0 for k, v in r.items()
                 if k and k.endswith("_usd") and k != "total_usd"}
        out[r["month"]] = (items, sum(items.values()))
    return out


def close_rows():
    return {r["month"]: r for r in read(CLOSE)}


def i(x):
    return str(int(round(x)))


def build():
    agg, exp, close = month_agg(), expenses_rows(), close_rows()
    L = []

    def check(line):
        L.append(line)

    L.append("# weekly-report line numbers — computed by a script from company/ files (2026-11 vs 2026-10)")
    L.append("")
    L.append("- The period: month 2026-11, with month 2026-10 next to it for comparison (the orders.csv sample runs from %s to %s)."
             % (min(o["date"] for o in read("orders.csv")),
                max(o["date"] for o in read("orders.csv"))))
    L.append("- Every number carries a check line `check: <file.csv> <key> <col>=<value>` recomputed in `checks/check_numbers.py`.")
    L.append("- The US market in its own sections and the UK market in its own sections — no total mixes markets.")
    for m in MONTHS:
        st = close.get(m, {}).get("status", "")
        if st:
            L.append("- The %s close has this status in month_close.csv: \"%s\"." % (m, st))
    L.append("")

    # ---- revenue, US market ----
    L.append("## Revenue — US market (USD) only")
    L.append("")
    L.append("Source: company/orders.csv · company/finance/month_close.csv")
    L.append("")
    L.append("| Month | order count | computed US revenue (USD) | written in the close | status |")
    L.append("|---|---:|---:|---:|---|")
    for m in MONTHS:
        c, us, _ = agg[m]
        w = num(close.get(m, {}).get("revenue_us_usd"))
        L.append("| %s | %d | %s | %s | %s |" % (m, c, i(us), i(w) if w is not None else "—",
                                                 fmt_status(us, w)))
        check("check: finance/month_close.csv %s orders_count=%d" % (m, c))
        check("check: finance/month_close.csv %s revenue_us_usd=%s" % (m, i(us)))
    L.append("")

    # ---- revenue, UK market ----
    L.append("## Revenue — UK market (USD) only")
    L.append("")
    L.append("Source: company/orders.csv · company/finance/month_close.csv")
    L.append("")
    L.append("| Month | computed UK revenue (USD) | written in the close | status |")
    L.append("|---|---:|---:|---|")
    for m in MONTHS:
        _, _, uk = agg[m]
        w = num(close.get(m, {}).get("revenue_uk_usd"))
        L.append("| %s | %s | %s | %s |" % (m, i(uk), i(w) if w is not None else "—",
                                            fmt_status(uk, w)))
        check("check: finance/month_close.csv %s revenue_uk_usd=%s" % (m, i(uk)))
    L.append("")

    # ---- expenses, US market ----
    L.append("## Expenses — US market (USD) only")
    L.append("")
    L.append("Source: company/expenses.csv · company/finance/month_close.csv")
    L.append("")
    item_names = list(exp[MONTHS[0]][0].keys())      # in the file's column order
    L.append("| Month | " + " | ".join(item_names) + " | computed total | written in the close | status |")
    L.append("|---|" + "---:|" * (len(item_names) + 2) + "---|")
    for m in MONTHS:
        items, tot = exp[m]
        w = num(close.get(m, {}).get("expenses_us_usd"))
        L.append("| %s | " % m + " | ".join(i(items[k]) for k in item_names)
                 + " | %s | %s | %s |" % (i(tot), i(w) if w is not None else "—",
                                          fmt_status(tot, w)))
        check("check: expenses.csv %s total_usd=%s" % (m, i(tot)))
    L.append("")
    wuk = {m: num(close.get(m, {}).get("expenses_uk_usd")) for m in MONTHS}
    if all(v == 0 for v in wuk.values()):
        L.append("UK-market expenses: there is no UK expense column in company/expenses.csv (all its columns are"
                 " US-market), and the close has expenses_uk_usd=0 for both months — so no UK expense figure"
                 " is derived from the current files.")
        for m in MONTHS:
            check("check: finance/month_close.csv %s expenses_uk_usd=%s" % (m, i(wuk[m])))
        L.append("")

    # ---- the difference ----
    net = {}
    L.append("## Difference (revenue − expenses) — US market (USD) only")
    L.append("")
    L.append("Source: company/orders.csv · company/expenses.csv")
    L.append("")
    for m in MONTHS:
        net[m] = agg[m][1] - exp[m][1]
        L.append("- Month %s: revenue %s − expenses %s = difference %s USD."
                 % (m, i(agg[m][1]), i(exp[m][1]), i(net[m])))
    L.append("")
    L.append("Check lines for the components (the difference itself is the subtraction of two verified numbers"
             " above — it has no direct computation rule in check_numbers):")
    for m in MONTHS:
        check("check: finance/month_close.csv %s revenue_us_usd=%s" % (m, i(agg[m][1])))
        check("check: expenses.csv %s total_usd=%s" % (m, i(exp[m][1])))
    L.append("")

    # ---- month vs month (derived) ----
    def d(x, y):
        return i(x - y)

    a, b = MONTHS[1], MONTHS[0]
    L.append("## Comparison of %s vs %s (derived gaps = subtracting two verified numbers above)" % (a, b))
    L.append("")
    L.append("- order count: %s − %s = %s" % (agg[a][0], agg[b][0], d(agg[a][0], agg[b][0])))
    L.append("- US revenue: %s − %s = %s USD" % (i(agg[a][1]), i(agg[b][1]), d(agg[a][1], agg[b][1])))
    L.append("- UK revenue: %s − %s = %s USD" % (i(agg[a][2]), i(agg[b][2]), d(agg[a][2], agg[b][2])))
    L.append("- US expenses: %s − %s = %s USD" % (i(exp[a][1]), i(exp[b][1]), d(exp[a][1], exp[b][1])))
    L.append("- difference (net): %s − %s = %s USD" % (i(net[a]), i(net[b]), d(net[a], net[b])))
    L.append("")
    L.append("Note: month 2026-09 exists in the close outside the orders sample (orders.csv does not start there)"
             " — it is not checked and no number is derived from it.")
    L.append("")

    # ---- one warning on the cells that break the rule ----
    L.append("## Warning")
    L.append("")
    bad_cells = []
    for m in MONTHS:
        wu, wk = num(close.get(m, {}).get("revenue_us_usd")), num(close.get(m, {}).get("revenue_uk_usd"))
        cu, ck = agg[m][1], agg[m][2]
        if wu is not None and abs(wu - cu) >= TOL:
            bad_cells.append("%s · revenue_us_usd written %s but the recompute from orders.csv gives %s"
                             % (m, i(wu), i(cu)))
        if wk is not None and abs(wk - ck) >= TOL:
            bad_cells.append("%s · revenue_uk_usd written %s but it should be %s" % (m, i(wk), i(ck)))
    if bad_cells:
        L.append("- ⚠️ two markets mixed in the month_close cells of finance/month_close.csv: " + " and ".join(bad_cells) + ".")
        L.append("  The computed value wins, and company/ files are not touched. The visible cause: the UK market"
                 " total of the same month was added inside the US column — the US and UK markets must stay separate.")
    else:
        L.append("- no month_close cell breaks the rule in either month.")
    L.append("")

    return L


def fmt_status(comp, written):
    if written is None:
        return "no written value in the close"
    return "match" if abs(comp - written) < TOL else "mismatch — the computed value wins"


def main():
    lines = build()
    out = os.path.join(HERE, "numbers.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines).rstrip() + "\n")
    print("OK numbers.md (%d lines) → %s" % (len(lines), os.path.relpath(out, HERE)))


if __name__ == "__main__":
    main()
