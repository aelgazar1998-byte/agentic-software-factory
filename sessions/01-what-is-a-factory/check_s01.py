#!/usr/bin/env python3
"""Score the session 01 missions.

Usage: python3 check_s01.py <path-to-your-s01-folder>

Reads the deliverable files the exercise names (s01/t02-price-gap.md, ...) and
checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a script actually run on the repo files
(see SOLUTION/README.md for the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, or ("re", pattern) for a required regex.
MISSIONS = [
    ("mission 2 — the price gap is not a loss", "t02-price-gap.md", [
        "ATL-WM-105",
        "640",
        "500",
        ("320,000", "320000"),
        ("2,600", "2600"),
        "110",
        ("70,400", "70400"),
        "fewer",
    ]),
    ("mission 4 — watch a factory run on a chain", "t04-handoffs.md", [
        ("re", r"\d{4}-\d{2}-\d{2}-weekly-report-\d+"),
        "PASS",
        "analyst",
        "writer",
        "human",
        ("re", r"(?:.*(?:->|→).*\n){5,}"),
    ]),
    ("mission 5 — true available", "t05-door.md", [
        "ATL-AC-030",
        ("CAI", "Cairo"),
        ("ALX", "Alexandria"),
        ("RIY", "Riyadh"),
        "18", "95", "23", "22",
        "prices_us_2026-05.csv",
        "pages/offer-fryer-2026-10.md",
        "support/claim-cl-0914.md",
        "index",
    ]),
    ("mission 7 — watch a rejection", "t07-rejection.md", [
        ("re", r"\d{4}-\d{2}-\d{2}-offer-page-planted"),
        ("exit=1", "FAIL"),
        "2490",
        "prices_us_2026-05",
        ("wants to see", "own work", "its own work"),
    ]),
    ("mission 9 — the gate in your hands", "t09-gate.md", [
        ("re", r"\d{4}-\d{2}-\d{2}"),
        "no, this is training",
        "check_",
        "reviewer",
        ("by rule", "by-rule", "checked by rule"),
    ]),
    ("mission 11 — pay for the difficulty", "t11-routing.md", [
        "easy", "medium", "hard",
        "cheap", "mid", "strong",
        ("3,000", "3000"),
        ("return-decision", "refund"),
        "analyst", "brief-check", "reviewer", "routing", "tester", "writer",
    ]),
]


def met(text, req):
    if isinstance(req, tuple) and req and req[0] == "re":
        return re.search(req[1], text) is not None
    if isinstance(req, tuple):
        return any(alt in text for alt in req)
    return req in text


def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_s01.py <your s01 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s01 folder first." % folder)
        return 1
    files = os.listdir(folder)
    if not any(f.endswith(".md") for f in files):
        print("FAIL — %s is empty — no deliverable files in it." % folder)
        return 1
    all_ok = True
    for title, fname, reqs in MISSIONS:
        path = os.path.join(folder, fname)
        if not os.path.isfile(path):
            print("FAIL — %s: missing %s" % (title, fname))
            all_ok = False
            continue
        text = open(path, encoding="utf-8", errors="replace").read()
        missing = [
            r[1] if isinstance(r, tuple) and r[0] == "re" else
            " or ".join(r) if isinstance(r, tuple) else r
            for r in reqs if not met(text, r)
        ]
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, ", ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all six missions PASS — session 01 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
