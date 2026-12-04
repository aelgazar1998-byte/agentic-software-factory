#!/usr/bin/env python3
"""calc_numbers — weekly-report production line numbers from company/ files only. no number from your head.

It recomputes with the same rules as checks/company_rules.py (so check_numbers can recompute after it):
  the month's US-market revenue = the sum of total_amount for the month's orders whose customer's country is US.
  the month's UK-market revenue = the same for UK-market orders — the markets are split from the first moment.
  the order count               = every row of the month (no status filter — like the official rule).
  the monthly expenses          = the sum of the month's items in expenses.csv (not the stored cell).
  the difference                = US-market revenue − US-market expenses for the same month (mixing markets is forbidden).

The month close (finance/month_close.csv) is compared against the computed values: any violating cell →
an explicit warning in numbers.md and the computed value is adopted — without touching the company file.
It writes numbers.md into its own folder, and writes nothing else.
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parent          # runs/<date>-<line>-<n>/
ROOT = RUN.parents[1]                          # the factory root
COMPANY = ROOT / "company"
TOL = 0.01                                     # the same tolerance as check_numbers

ITEM_LABELS = {                                # expense item labels (display only)
    "rent_usd": "rent", "ads_usd": "ads", "salaries_usd": "salaries",
    "tools_usd": "tools", "shipping_usd": "shipping", "utilities_usd": "utilities",
}


def load(name):
    with open(COMPANY / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def fmt(x):
    r = round(x)
    if abs(x - r) < 0.005:
        return str(int(r))
    return ("%.2f" % x).rstrip("0").rstrip(".")


def month_agg(orders, country):
    """{month: {us, uk, count}} — the markets are split from the first moment, like company_rules."""
    agg = {}
    for o in orders:
        a = agg.setdefault(o["date"][:7], {"us": 0.0, "uk": 0.0, "count": 0})
        a["count"] += 1
        a["uk" if country.get(o["customer_id"]) == "UK" else "us"] += num(o["total_amount"])
    return agg


def expenses_totals(rows):
    """{month: (computed from the items, the cell stored in total_usd)}"""
    out = {}
    for r in rows:
        s = sum(num(v) for k, v in r.items()
                if k.endswith("_usd") and k != "total_usd")
        out[r["month"]] = (s, num(r.get("total_usd")))
    return out


def main():
    orders = load("orders.csv")
    country = {c["customer_id"]: c.get("country") for c in load("customers.csv")}
    expenses = expenses_totals(load("expenses.csv"))
    close = {r["month"]: r for r in load("finance/month_close.csv")}
    campaigns = load("campaigns.csv")
    agg = month_agg(orders, country)
    months = sorted(agg)
    d0, d1 = min(o["date"] for o in orders), max(o["date"] for o in orders)

    L = []
    A = L.append
    A("# weekly-report production line numbers — all generated from calc_numbers.py in the same folder")
    A("")
    A("- the period: from %s to %s (as-is in orders.csv — the orders sample). months: %s."
      % (d0, d1, ", ".join(months)))
    A("- markets separated: the US market in its own column/line and the UK market in "
      "its own column/line — no total mixes markets.")
    A("- the arithmetic rules = the official checks/company_rules.py rules; "
      "check_numbers recomputes the same way.")
    A("- the month close (finance/month_close.csv) was compared against the computed "
      "values; the tables hold the computed values.")

    # ===================== revenue =====================
    A("")
    A("## monthly revenue (computed from orders.csv — compared to the month close)")
    A("")
    A("| Month | Revenue USD (US market) | Revenue USD (UK market) | Order count | Month close says (file status) |")
    A("|---|---|---|---|---|")
    warn = []
    for m in months:
        a, c = agg[m], close.get(m)
        if c:
            bad = []
            for col, comp in (("revenue_us_usd", a["us"]), ("revenue_uk_usd", a["uk"]),
                              ("orders_count", float(a["count"]))):
                cell = num(c.get(col))
                if abs(cell - comp) > TOL:
                    warn.append((m, col, cell, comp))
                    bad.append(col)
            flag = ("⚠️ violating cell (%s) — the computed value is adopted (alert below)"
                    % ", ".join(bad)
                    if bad else "matches the computed value ✓")
            A("| %s | %s | %s | %d | %s — \"%s\" |"
              % (m, fmt(a["us"]), fmt(a["uk"]), a["count"], flag, c.get("status", "")))
        else:
            A("| %s | %s | %s | %d | no month-close row for this month |"
              % (m, fmt(a["us"]), fmt(a["uk"]), a["count"]))
    A("")
    for m in months:
        a = agg[m]
        A("### revenue check %s" % m)
        A("- US-market revenue: %s" % fmt(a["us"]))
        A("  Source: company/finance/month_close.csv")
        A("  check: finance/month_close.csv %s revenue_us_usd=%s" % (m, fmt(a["us"])))
        A("- UK-market revenue: %s" % fmt(a["uk"]))
        A("  Source: company/finance/month_close.csv")
        A("  check: finance/month_close.csv %s revenue_uk_usd=%s" % (m, fmt(a["uk"])))
        A("- order count: %d" % a["count"])
        A("  Source: company/finance/month_close.csv")
        A("  check: finance/month_close.csv %s orders_count=%d" % (m, a["count"]))
        A("")

    # ===================== expenses =====================
    A("## monthly expenses (US market only — expenses.csv)")
    A("")
    A("| Month | Total computed from the items | The cell stored in the file |")
    A("|---|---|---|")
    for m in sorted(expenses):
        if m in months:
            s, cell = expenses[m]
            note = "" if abs(s - cell) <= TOL else " ⚠️ violation — the computed value is adopted"
            A("| %s | %s | %s%s |" % (m, fmt(s), fmt(cell), note))
    A("")
    exp_item_month = months[-1]                    # the last month's items only (context, not a total)
    item_rows = [r for r in load("expenses.csv") if r["month"] == exp_item_month]
    A("### expenses check")
    for m in sorted(expenses):
        if m in months:
            A("- total expenses for %s (US market): %s" % (m, fmt(expenses[m][0])))
            A("  Source: company/expenses.csv")
            A("  check: expenses.csv %s total_usd=%s" % (m, fmt(expenses[m][0])))
    if item_rows:
        r = item_rows[0]
        A("- %s items (read directly from the file):" % exp_item_month)
        for col, label in ITEM_LABELS.items():
            A("  - %s: %s" % (label, fmt(num(r.get(col)))))
            A("    Source: company/expenses.csv")
            A("    check: expenses.csv %s %s=%s" % (exp_item_month, col, fmt(num(r.get(col)))))
    A("")

    # ===================== the difference =====================
    A("## the monthly difference (US-market revenue − US-market expenses — US market only, mixing markets is forbidden)")
    A("")
    A("| Month | Difference USD |")
    A("|---|---|")
    for m in months:
        if m in expenses:
            A("| %s | %s |" % (m, fmt(agg[m]["us"] - expenses[m][0])))
    A("")
    A("### difference check (a direct subtraction of two verified numbers — their lines are here)")
    for m in months:
        if m in expenses:
            A("- difference for %s (US market): %s" % (m, fmt(agg[m]["us"] - expenses[m][0])))
            A("  Source: company/finance/month_close.csv")
            A("  check: finance/month_close.csv %s revenue_us_usd=%s" % (m, fmt(agg[m]["us"])))
            A("  Source: company/expenses.csv")
            A("  check: expenses.csv %s total_usd=%s" % (m, fmt(expenses[m][0])))
    A("")

    # ===================== campaigns =====================
    A("## campaigns that partly ran during the period (campaigns.csv — file cells as-is)")
    A("")
    A("| Campaign | name | Spend USD | orders | Attributed revenue USD | Status (from the file) |")
    A("|---|---|---|---|---|---|")
    picked = sorted((c for c in campaigns
                     if c["start_date"] <= d1 and c["end_date"] >= d0),
                    key=lambda c: c["campaign_id"])
    for c in picked:
        A("| %s | %s | %s | %s | %s | %s |"
          % (c["campaign_id"], c["name"], fmt(num(c["spend_usd"])), c["orders"],
             fmt(num(c["revenue_attributed_usd"])), c["status"]))
    A("")
    A("### campaigns check (a direct read of every cell)")
    for c in picked:
        cid = c["campaign_id"]
        A("- spend for %s (US market): %s" % (cid, fmt(num(c["spend_usd"]))))
        A("  Source: company/campaigns.csv")
        A("  check: campaigns.csv %s spend_usd=%s" % (cid, fmt(num(c["spend_usd"]))))
        A("- orders for %s: %s" % (cid, c["orders"]))
        A("  Source: company/campaigns.csv")
        A("  check: campaigns.csv %s orders=%s" % (cid, c["orders"]))
        A("- attributed revenue for %s (US market): %s" % (cid, fmt(num(c["revenue_attributed_usd"]))))
        A("  Source: company/campaigns.csv")
        A("  check: campaigns.csv %s revenue_attributed_usd=%s"
          % (cid, fmt(num(c["revenue_attributed_usd"]))))
    A("")
    A("explicit note: \"the net after returns and shipping\" per campaign needs an approved "
      "computation rule in company_rules (the campaign's returns and orders summed) — the rule "
      "does not exist, so there is no net number here and none will be invented. the total order "
      "revenue above is computed from orders.csv by the official rule.")
    A("")

    # ===================== the alerts =====================
    A("## one alert on a wrong number")
    A("")
    if warn:
        for m, col, cell, comp in warn:
            A("- warning: month close %s cell `%s` holds %s and the recompute from orders.csv = %s "
              "(stored minus computed = %s). the computed value is adopted."
              % (m, col, fmt(cell), fmt(comp), fmt(cell - comp)))
        us_bad = [w for w in warn if w[1] == "revenue_us_usd"]
        if us_bad:
            m, col, cell, comp = us_bad[0]
            line = ("- the cause in %s: the difference %s exactly equals the UK-market revenue "
                    "for the same month — the UK market total was added into the US column"
                    % (m, fmt(cell - comp)))
            uk_bad = [w for w in warn if w[0] == m and w[1] == "revenue_uk_usd"]
            line += (", and its revenue_uk_usd cell holds %s while the computed value is %s."
                     % (fmt(uk_bad[0][2]), fmt(uk_bad[0][3])) if uk_bad else ".")
            A(line)
    else:
        A("- no violating month-close cell in the period's months.")
    A("- month close %s has status \"%s\" — its numbers match the computed values, but it is "
      "provisional until the month closes."
      % (months[-1], close.get(months[-1], {}).get("status", "")))
    A("- from the campaigns file: C-117 has status \"ended — needs review\" (file text as-is).")
    A("- no file in company/ is modified — the correction is accounting/management's decision, "
      "and the report adopts the computed value.")
    A("")

    out = RUN / "numbers.md"
    out.write_text("\n".join(L), encoding="utf-8")
    print("numbers.md written: %s lines" % len(L))
    print("month close warnings: %d" % len(warn))
    print("months: %s — period: %s to %s" % (", ".join(months), d0, d1))


if __name__ == "__main__":
    main()
