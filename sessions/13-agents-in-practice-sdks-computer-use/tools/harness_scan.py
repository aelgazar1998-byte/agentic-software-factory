#!/usr/bin/env python3
"""Scan the Atlas Home repo for the harness around its model (session 13, mission 1).

An agent = an LLM in a loop calling tools; the harness is everything around the
model. This tool prints the three pieces of harness this repo builds its
production line from: the loop order, the engines (as routing tiers - the names
themselves stay in factory/models.conf, the only file allowed to hold them),
and the AI-layer parts on disk.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, conf_roles, independence_rule


def order_line():
    """The runner order sentence, verbatim from run-line.md."""
    path = os.path.join(ROOT, "factory", "commands", "run-line.md")
    text = open(path, encoding="utf-8").read()
    m = re.search(r"The order the runner follows: (.+)", text)
    return m.group(1).strip() if m else None


def main():
    print("== the loop - factory/commands/run-line.md ==")
    order = order_line()
    print(order)
    print("arrow handoffs in the order line:", order.count("←"))
    stops = [w for w in ["brief", "analyst", "writer", "checks", "reviewer",
                         "tester", "gate"] if w in order.lower()]
    print("stops found in the order line (%d): %s" % (len(stops), ", ".join(stops)))

    print()
    print("== the engines - factory/models.conf (names live only there) ==")
    for role, _engine, tier in conf_roles():
        print("%s -> %s tier" % (role, tier))
    rule = independence_rule()
    print("independence rule: %s" % (rule if rule else "MISSING"))

    print()
    print("== the harness parts on disk ==")
    def count(pattern):
        return len(glob.glob(os.path.join(ROOT, pattern)))
    parts = [
        ("CLAUDE.md", os.path.exists(os.path.join(ROOT, "CLAUDE.md")),
         "working rules every agent reads first"),
        ("factory/skills/", len(os.listdir(os.path.join(ROOT, "factory", "skills"))),
         "production lines incl. the _template"),
        ("factory/commands/", count("factory/commands/*.md"),
         "slash commands for the line"),
        ("factory/agents/", count("factory/agents/*.md"),
         "agent cards incl. routing"),
        ("factory/delegation/", count("factory/delegation/*.md"),
         "send a role to another engine"),
        ("checks/", count("checks/*.py"),
         "scripts that exit 0/1"),
        ("mcp/company_door.py", os.path.exists(os.path.join(ROOT, "mcp", "company_door.py")),
         "the one door to the company data"),
    ]
    present = 0
    for name, n, what in parts:
        ok = bool(n)
        present += 1 if ok else 0
        print("%-20s %s   (%s)" % (name, ("yes" if ok else "NO"), what))
    print("%d of %d parts present." % (present, len(parts)))


if __name__ == "__main__":
    main()
