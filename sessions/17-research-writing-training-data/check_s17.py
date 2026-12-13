#!/usr/bin/env python3
"""Score the session 17 missions.

Usage: python3 check_s17.py <path-to-your-s17-folder>

Reads the deliverable files the exercise names (s17/t01-trust.md, ...) and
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
# Commas are stripped from the text before matching, so "26,047,320"
# satisfies "26047320".
MISSIONS = [
    ("mission 1 — the confident wrong revenue", "t01-trust.md", [
        "26047320",
        "25841020",
        "206300",
        "revenue_us_usd=25841020",
        ("lead"),
        ("verdict"),
        ("exit=1", "exit 1", "FAIL"),
    ]),
    ("mission 2 — the receipt check", "t04-receipts.md", [
        "401", "6000", "1800", "120",
        "prices_us_2026-05",
        "2990",
        ("not supported", "does not say", "refused"),
        ("recomputed", "never hand-written"),
    ]),
    ("mission 3 — the jury and the librarian", "t06-jury.md", [
        "acceptance.md",
        "status=old",
        "cancelled price list",
        ("only those two files", "those two files", "two files"),
        ("three old", "3 old"),
    ]),
    ("mission 4 — slop: load-bearing vs typography", "t08-slop.md", [
        "claim without a source",
        "cheapest",
        "2490",
        "every claim has a source",
        ("Guaranteed", "guaranteed"),
        "Experts believe",
        ("em dash", "em-dash"),
        ("0 claims", "zero claims", "Zero claims"),
    ]),
    ("mission 5 — the repo's synthetic pipeline", "t11-pipeline.md", [
        "make_company",
        ("byte for byte", "byte-for-byte"),
        "check_numbers",
        "reviewer",
        "attempts",
        "old_price_on_page",
        "month_close_mixed_market",
        "stock_shown_available_but_reserved",
        ("never hand-written", "recomputed"),
    ]),
    ("mission 6 — run the collapse", "t13-collapse.md", [
        "purple",
        ("generation 1", "generation one"),
        "yellow",
        ("rare"),
        ("red 20"),
        ("7 marbles"),
        ("anchor"),
        ("accumulate", "never throw away"),
    ]),
    ("mission 7 — the adapter math", "t15-lora.md", [
        "3670016",
        "73728",
        "147456",
        ("fine-tuned"),
        "500",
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
        print("usage: python3 check_s17.py <your s17 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s17 folder first." % folder)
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
        text = text.replace(",", "")  # 26,047,320 == 26047320
        missing = [
            r if not isinstance(r, tuple) else " or ".join(r)
            for r in reqs if not met(text, r)
        ]
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, ", ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all seven missions PASS — session 17 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
