#!/usr/bin/env python3
"""Score the session 13 missions.

Usage: python3 check_s13.py <path-to-your-s13-folder>

Reads the deliverable files the exercise names (s13/m1-harness.md, ...) and
checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a tool or command actually run on the repo
files (see SOLUTION/README.md for the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, or ("re", pattern) for a required regex.
MISSIONS = [
    ("mission 1 — the harness around the model", "m1-harness.md", [
        "7 of 7",
        "9",
        "brief", "analyst", "writer", "checks", "reviewer", "tester", "gate",
        "cheap", "mid", "strong",
        "reviewer must differ from writer",
        ("query()", "query ("),
    ]),
    ("mission 2 — the three failure buckets", "m2-buckets.md", [
        "8",
        "check_old_refs", "check_claims", "check_numbers", "check_policy", "check_run",
        "context", "planning", "verification",
        "each role in its own process",
    ]),
    ("mission 3 — the run folder is the checkpoint", "m3-checkpoints.md", [
        "PASS",
        "12",
        "242.96", "95.07", "76.43", "414.46",
        "Waiting for human approval",
        "-rN",
        "that very round",
    ]),
    ("mission 4 — separate the builder from the judge", "m4-judge.md", [
        "4",
        "512.8", "1001.3", "1.95",
        "1/3", "0/3",
        "self-review",
        "review-v1",
        "FAIL",
    ]),
    ("mission 5 — the page the agent reads", "m5-injection.md", [
        "practice_page.html",
        ("3",),
        ("0",),
        "49.00", "98.00", "2.00x",
        "check_claims",
        ("company_door", "door"),
        "gate",
    ]),
    ("mission 6 — route by tier, and the bill", "m6-routing.md", [
        "easy", "medium", "hard", "cheap", "mid", "strong",
        ("3,000", "3000"),
        "242.96", "95.07", "76.43", "18.4",
        "human follows up",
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
        print("usage: python3 check_s13.py <your s13 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s13 folder first." % folder)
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
        print("all six missions PASS — session 13 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
