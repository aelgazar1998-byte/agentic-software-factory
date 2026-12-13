#!/usr/bin/env python3
"""Routing tiers and the measured bill of one real run (session 13, mission 6).

Usage: python3 route_cost.py runs/<date>-<line>-<n>

Prints the difficulty table and the money rule from factory/agents/routing.md,
each role's routing tier (engine names stay in factory/models.conf), and the
seconds each role actually took in the given run's log.jsonl - including the
share the strong tier paid.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, conf_roles, independence_rule


def main():
    if len(sys.argv) != 2:
        print("usage: python3 route_cost.py runs/<date>-<line>-<n>")
        return 1
    run = sys.argv[1].rstrip("/")
    log_path = os.path.join(ROOT, run, "log.jsonl")
    if not os.path.isfile(log_path):
        print("FAIL - no log.jsonl in %s" % run)
        return 1

    routing = open(os.path.join(ROOT, "factory", "agents", "routing.md"),
                   encoding="utf-8").read()
    print("== routing.md - difficulty -> tier ==")
    for lvl, what, tier in re.findall(r"^\| (\w+) \| ([^|]+) \| (\w+ tier) \|",
                                      routing, re.M):
        print("%-6s -> %-12s (%s)" % (lvl, tier, what.strip()))
    money = re.search(r"- (Any money or refund above[^\n]+)", routing)
    print("money rule: %s" % money.group(1).strip() if money else "money rule: MISSING")

    print()
    print("== roles -> tier (factory/models.conf; names live only there) ==")
    for role, _engine, tier in conf_roles():
        print("%s -> %s tier" % (role, tier))
    print("independence rule: %s" % ("present" if independence_rule() else "MISSING"))

    rows = [json.loads(l) for l in open(log_path, encoding="utf-8")]
    measured = [(r["who"], r["seconds"]) for r in rows if r.get("seconds", 0) > 1]
    total = sum(s for _, s in measured)
    print()
    print("== measured cost of one run (%s) ==" % run)
    print(" | ".join("%s %.2fs" % (w, s) for w, s in measured) + " | total %.2fs" % total)
    reviewer = [s for w, s in measured if w == "reviewer"]
    if reviewer and total:
        print("the strong tier took %.1f%% of the measured role seconds (%.2f of %.2f)"
              % (100.0 * reviewer[0] / total, reviewer[0], total))
        print("and it is the only role the conf must keep different from the writer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
