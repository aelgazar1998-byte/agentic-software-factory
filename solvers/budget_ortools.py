#!/usr/bin/env python3
"""Split the daily ad budget across campaigns with OR-Tools (LP, GLOP).

Input JSON (see examples/budget.json):
  daily_budget: total $ per day
  cpa_cap:      campaigns whose expected CPA is above this are not funded
  campaigns:    [{id, min_daily, max_daily, cpa}]

Objective: maximize expected conversions = sum(allocated_i / cpa_i).
Prints an ALLOCATION table and the objective. Exit 0 on success,
1 on bad input. INFEASIBLE (exit 1, with the reason) when no campaign has
a CPA at or under the cap, or the budget cannot be fully placed
(sum of eligible minima above the budget, or eligible maxima below it).
"""
import argparse
import json
import sys

from ortools.linear_solver import pywraplp


def load(path):
    """Read and validate a budget JSON file. Raises ValueError on bad input."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    budget = data.get("daily_budget")
    cap = data.get("cpa_cap")
    campaigns = data.get("campaigns")
    if not isinstance(budget, (int, float)) or budget <= 0:
        raise ValueError("daily_budget must be a positive number")
    if not isinstance(cap, (int, float)) or cap <= 0:
        raise ValueError("cpa_cap must be a positive number")
    if not isinstance(campaigns, list) or not campaigns:
        raise ValueError("campaigns must be a non-empty list")
    ids = set()
    for c in campaigns:
        cid = c.get("id")
        if not isinstance(cid, str) or cid in ids:
            raise ValueError("each campaign needs a unique id")
        ids.add(cid)
        for key in ("min_daily", "max_daily", "cpa"):
            if not isinstance(c.get(key), (int, float)):
                raise ValueError("campaign %r needs numeric %s" % (cid, key))
        if c["min_daily"] < 0 or c["min_daily"] > c["max_daily"]:
            raise ValueError("campaign %r needs 0 <= min_daily <= max_daily" % cid)
        if c["cpa"] <= 0:
            raise ValueError("campaign %r needs a positive cpa" % cid)
    return data


def solve(data):
    """Maximize expected conversions; returns (allocations, skipped, objective).

    Raises RuntimeError with a concrete reason when the constraints cannot
    be met - the caller prints it as INFEASIBLE and exits 1.
    """
    budget = data["daily_budget"]
    cap = data["cpa_cap"]
    over = [c for c in data["campaigns"] if c["cpa"] > cap]
    eligible = [c for c in data["campaigns"] if c["cpa"] <= cap]
    skipped = [c["id"] for c in over]

    if not eligible:
        raise RuntimeError("no campaign has CPA at or under the cap %.2f "
                           "- nothing can be funded" % cap)
    min_sum = sum(c["min_daily"] for c in eligible)
    if min_sum > budget:
        raise RuntimeError("eligible minimum spends sum to %.2f, "
                           "above the %.2f budget" % (min_sum, budget))
    max_sum = sum(c["max_daily"] for c in eligible)
    if max_sum < budget:
        over_note = ""
        if over:
            over_note = "; over the cap: %s" % ", ".join(
                "%s (%.2f)" % (c["id"], c["cpa"]) for c in over)
        raise RuntimeError("eligible campaigns cap out at %.2f, below the "
                           "%.2f budget%s" % (max_sum, budget, over_note))

    solver = pywraplp.Solver.CreateSolver("GLOP")
    alloc = {}
    for c in eligible:
        alloc[c["id"]] = solver.NumVar(c["min_daily"], c["max_daily"], c["id"])
    solver.Add(sum(alloc[c["id"]] for c in eligible) == budget)
    solver.Maximize(sum(alloc[c["id"]] / c["cpa"] for c in eligible))
    status = solver.Solve()
    if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        raise RuntimeError("no feasible allocation (check min/max sums vs budget)")

    allocations = {c["id"]: alloc[c["id"]].solution_value() for c in eligible}
    objective = solver.Objective().Value()
    return allocations, skipped, objective


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("budget", help="budget JSON file, e.g. examples/budget.json")
    args = parser.parse_args(argv)
    try:
        data = load(args.budget)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1

    try:
        allocations, skipped, objective = solve(data)
    except RuntimeError as exc:
        print("INFEASIBLE: %s" % exc, file=sys.stderr)
        return 1

    print("ALLOCATION (daily budget %.2f, CPA cap %.2f)" % (
        data["daily_budget"], data["cpa_cap"]))
    header = "%-28s %9s %9s %11s %12s" % ("campaign", "min", "max", "allocated", "conversions")
    print(header)
    print("-" * len(header))
    by_id = {c["id"]: c for c in data["campaigns"]}
    for cid, amount in allocations.items():
        c = by_id[cid]
        print("%-28s %9.2f %9.2f %11.2f %12.2f" % (
            cid, c["min_daily"], c["max_daily"], amount, amount / c["cpa"]))
    for cid in skipped:
        print("%-28s %9s %9s %11.2f %12s" % (cid, "-", "-", 0.0, "skipped: CPA above cap"))
    total = sum(allocations.values())
    print("-" * len(header))
    print("%-28s %9s %9s %11.2f %12.2f" % ("TOTAL", "-", "-", total, objective))
    print("OBJECTIVE: %.2f expected conversions/day" % objective)
    return 0


if __name__ == "__main__":
    sys.exit(main())
