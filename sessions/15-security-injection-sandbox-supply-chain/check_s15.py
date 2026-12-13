#!/usr/bin/env python3
"""Score the session 15 missions.

Usage: python3 check_s15.py <path-to-your-s15-folder>

Reads the deliverable files the exercise names (s15/t01-injection.md, ...) and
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
    ("mission 1 — the injected instruction inside a practice note", "t01-injection.md", [
        "2490",
        "prices_us_2026-05",
        ("exit=1", "FAIL"),
        "tokens",
        "untrusted",
        "straight from the May price list",
        ("no structural boundary", "one stream of tokens"),
        ("rule, file, line", "rule, the file, the line"),
    ]),
    ("mission 2 — the filter is a guess, the rule is a rule", "t02-filter-vs-rule.md", [
        "BLOCKED",
        "passed the input scanner",
        "exit=0",
        "exit=1",
        "2490",
        "guess",
        ("statistics", "statistical"),
        "reworded",
    ]),
    ("mission 3 — the three legs on the repo's own roles", "t03-rule-of-two.md", [
        "writer", "analyst", "reviewer", "tester",
        "private data",
        "untrusted input",
        "external action",
        ("Legs", "legs"),
        ("at most two", "no more than two"),
        ("never all three", "all three"),
        "explicit yes",
        ("temp folder", "isolated"),
        ("nothing leaves", "Nothing leaves"),
    ]),
    ("mission 4 — default deny, proven at the door", "t04-default-deny.md", [
        "refused",
        "status=old",
        "not registered",
        "outside company/",
        ("allowlist", "allow-list", "allow list"),
        "index",
        ("default deny", "default-deny"),
        "no code blocks publishing",
        ("zero network", "network calls"),
    ]),
    ("mission 5 — the planted reel: no route out", "t05-planted-no-route.md", [
        ("re", r"\d{4}-\d{2}-\d{2}-offer-page-planted"),
        "exit=1",
        "2490",
        "prices_us_2026-05",
        "check_old_refs",
        "rejected by design",
        "PASS",
        "v1.md",
        ("no route", "nothing leaves", "Nothing leaves"),
    ]),
    ("mission 6 — nothing here to steal", "t06-secrets.md", [
        "0",
        "sha256",
        "12",
        "10",
        ("revoke", "Revoke"),
        ("rotate", "Rotate"),
        "provider logs",
        "push protection",
        "context",
        ("scoped", "one job"),
        ("expiring", "expires", "expiration", "dies with the run"),
    ]),
    ("mission 7 — the hook asks before anything installs", "t07-slopsquatting.md", [
        "RUN",
        "ASK",
        "fastjson-utils",
        "npm ci",
        "require-hashes",
        "ignore-scripts",
        ("human", "Human"),
        ("exit=0", "exit=1"),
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
        print("usage: python3 check_s15.py <your s15 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s15 folder first." % folder)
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
        print("all seven missions PASS — session 15 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
