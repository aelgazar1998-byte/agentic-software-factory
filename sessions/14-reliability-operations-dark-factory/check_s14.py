#!/usr/bin/env python3
"""Score the session 14 missions.

Usage: python3 check_s14.py <path-to-your-s14-folder>

Reads the deliverable files the exercise names (s14/m1-errors.md, ...) and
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
    ("mission 1 — the five kinds of errors", "m1-errors.md", [
        "18",
        "11", "7",
        ("rate_limit", "rate limit"),
        "12.6",
        "insufficient_quota",
        "2.7", "1.2",
        ("retry-after", "retry_after"),
        "backoff",
        "200",
        "stream",
        "spend cap",
    ]),
    ("mission 2 — the wait is engineering", "m2-own-the-loop.md", [
        "3.0x",
        "9",
        "5.6",
        "2.7",
        "0.036",
        "31.7",
        "60",
        "8",
        "0.016",
        "fallback",
        "jitter",
        ("495",),
        "spend cap",
    ]),
    ("mission 3 — the batch", "m3-batch.md", [
        "bch-practice-001",
        "24",
        "custom_id",
        "by position: 1",
        "succeeded 20",
        ("canceled 1",),
        ("expired 2",),
        "17,820",
        "5,300",
        "0.1330",
        "0.0665",
        "50.0%",
        "idempotent",
        "duplicates 0",
        "tck-3011",
        "24-hour",
    ]),
    ("mission 4 — logs, metrics, traces", "m4-telemetry.md", [
        "12",
        "242.96", "95.07", "76.43",
        "414.84", "34.6",
        "83103",
        "conv-01",
        "3,200",
        "1,600",
        "2.0x",
        "700",
        "6",
        "34.0",
        "21.5",
        "shop tool",
        "gen_ai",
        "Development",
        "metrics",
    ]),
    ("mission 5 — when multi-agent helps, and how it fails", "m5-failure-modes.md", [
        "22",
        "8", "14",
        "specification",
        ("inter-agent", "interagent"),
        "verification",
        "2 · 2 · 1",
        "2 · 2 · 3",
        "27.1",
        "8.1",
        "70",
        "45",
        "coordinator never writes",
        ("split the reading",),
    ]),
    ("mission 6 — the dark factory", "m6-dark-factory.md", [
        "26",
        ("18",),
        "69.2",
        "50.0",
        "83.5",
        "30.8",
        "check_run",
        "2490",
        "2990",
        "not ok",
        "Waiting for human approval",
        ("closed loop", "closed-loop", "closed"),
        "after-1",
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
        print("usage: python3 check_s14.py <your s14 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s14 folder first." % folder)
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
        print("all six missions PASS — session 14 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
