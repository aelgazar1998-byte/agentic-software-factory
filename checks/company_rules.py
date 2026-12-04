#!/usr/bin/env python3
"""company_rules — the official arithmetic rules for the Atlas Home data (a fictional company).

One source of truth for every check: check_numbers (data and output) and check_answers
read from here. Any new rule is written once, in this file.

Rules per file (column ← how it is computed):
  expenses.csv            total_usd            = sum of the month's items
  stock.csv               available            = on_hand − reserved
  purchase_orders.csv     total_cost_usd       = qty × unit_cost_usd
  supplier_invoices.csv   total_billed_usd     = qty_billed × unit_cost_billed_usd
  orders.csv              total_amount         = qty × unit_price
  returns.csv             refund_amount        = the total_amount of the linked order
  customers.csv           orders_count         = the customer's order count from orders.csv
                          lifetime_amount      = the sum of their total_amount
  finance/month_close.csv revenue_us_usd       = the month's US-market orders total (from orders.csv)
                          revenue_uk_usd       = the same month, UK market only
                          orders_count         = the orders in that month from orders.csv
Note: a month missing from orders.csv (like 2026-09) is not checked — there is no source to compute it from.
Markets are read from the customer's country in customers.csv (US / UK).

The row key in check lines = the first column. When the file has a double key (stock: sku+warehouse)
it is written key1@key2 — like:  check: stock.csv ATL-AC-030@WH-CAI-1 available=18
"""
import csv
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")

_cache = {}


def load(name):
    """Read a company/ file (path relative inside company/) with caching."""
    if name not in _cache:
        path = os.path.join(COMPANY, name)
        if not os.path.isfile(path):
            _cache[name] = None
        else:
            with open(path, encoding="utf-8") as f:
                _cache[name] = list(csv.DictReader(f))
    return _cache[name]


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _orders_index():
    idx = {}
    for o in load("orders.csv") or []:
        idx[o["order_id"]] = o
    return idx


def _country_index():
    return {c["customer_id"]: c.get("country") for c in load("customers.csv") or []}


def _month_agg():
    """{month: {us, uk, count}} computed from orders.csv — markets split by the customer's country."""
    country = _country_index()
    agg = {}
    for o in load("orders.csv") or []:
        m = o["date"][:7]
        a = agg.setdefault(m, {"us": 0.0, "uk": 0.0, "count": 0})
        a["count"] += 1
        t = _num(o["total_amount"]) or 0.0
        if country.get(o["customer_id"]) == "UK":
            a["uk"] += t
        else:
            a["us"] += t
    return agg


_cust_agg_cache = None


def _cust_agg():
    """{customer_id: (count, sum)} computed once from orders.csv."""
    global _cust_agg_cache
    if _cust_agg_cache is None:
        agg = {}
        for o in load("orders.csv") or []:
            c = agg.setdefault(o["customer_id"], [0, 0.0])
            c[0] += 1
            c[1] += _num(o["total_amount"]) or 0.0
        _cust_agg_cache = agg
    return _cust_agg_cache


def expected_value(fname, row, col):
    """The expected value of a column in a file row — or None when no rule covers it."""
    if fname == "expenses.csv" and col == "total_usd":
        s = 0.0
        for k, v in row.items():
            if k.endswith("_usd") and k != "total_usd":
                n = _num(v)
                if n is not None:
                    s += n
        return s
    if fname == "stock.csv" and col == "available":
        on, res = _num(row.get("on_hand")), _num(row.get("reserved"))
        if on is not None and res is not None:
            return on - res
        return None
    if fname == "purchase_orders.csv" and col == "total_cost_usd":
        q, u = _num(row.get("qty")), _num(row.get("unit_cost_usd"))
        return q * u if q is not None and u is not None else None
    if fname == "supplier_invoices.csv" and col == "total_billed_usd":
        q, u = _num(row.get("qty_billed")), _num(row.get("unit_cost_billed_usd"))
        return q * u if q is not None and u is not None else None
    if fname == "orders.csv" and col == "total_amount":
        q, u = _num(row.get("qty")), _num(row.get("unit_price"))
        return q * u if q is not None and u is not None else None
    if fname == "returns.csv" and col == "refund_amount":
        o = _orders_index().get(row.get("order_id"))
        return _num(o.get("total_amount")) if o else None
    if fname == "customers.csv" and col in ("orders_count", "lifetime_amount"):
        c = _cust_agg().get(row.get("customer_id"))
        if c is None:
            return None
        return float(c[0]) if col == "orders_count" else c[1]
    if fname.endswith("month_close.csv") and col in ("revenue_us_usd", "revenue_uk_usd", "orders_count"):
        a = _month_agg().get(row.get("month"))
        if a is None:
            return None      # a month outside the sample — not checked
        return {"revenue_us_usd": a["us"], "revenue_uk_usd": a["uk"],
                "orders_count": float(a["count"])}[col]
    return None


def keyed_rows(fname):
    """Returns {(key1[,key2]): row} for every row of the file."""
    rows = load(fname) or []
    out = {}
    for r in rows:
        vals = list(r.values())
        k1 = vals[0] if vals else ""
        k2 = vals[1] if len(vals) > 1 else ""
        out[k1] = r
        out["%s@%s" % (k1, k2)] = r
    return out


RULE_COLS = {
    "expenses.csv": ["total_usd"],
    "stock.csv": ["available"],
    "purchase_orders.csv": ["total_cost_usd"],
    "supplier_invoices.csv": ["total_billed_usd"],
    "orders.csv": ["total_amount"],
    "returns.csv": ["refund_amount"],
    "customers.csv": ["orders_count", "lifetime_amount"],
    "finance/month_close.csv": ["revenue_us_usd", "revenue_uk_usd", "orders_count"],
}


def scan_company_problems():
    """Checks the company/ files themselves: any cell not following its rule = a problem.
    This is what catches the planted problems in the data (exit 1 expected in test.sh)."""
    problems = []
    for fname, cols in RULE_COLS.items():
        rows = load(fname)
        if not rows:
            continue
        for i, row in enumerate(rows, 2):
            for col in cols:
                exp = expected_value(fname, row, col)
                got = _num(row.get(col))
                if exp is None or got is None:
                    continue
                if abs(exp - got) > 0.01:
                    problems.append("%s line %d: %s is written as %.0f but should be %.0f — the cell does not follow the rule"
                                    % (fname, i, col, got, exp))
    return problems
