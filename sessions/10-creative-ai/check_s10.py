#!/usr/bin/env python3
"""Score the session 10 missions.

Usage: python3 check_s10.py <path-to-your-s10-folder>

Reads the deliverable files the exercise names (s10/t02-latents.md, ...) and
checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a script actually run on the repo files
and the practice data (see SOLUTION/README.md for the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, or ("re", pattern) for a required regex.
MISSIONS = [
    ("mission 2 — the latent is where generation happens", "t02-latents.md", [
        ("196,608", "196608"),
        ("8,192", "8192"),
        "24",
        ("5,598,720,000", "5598720000", "5.6 GB"),
        "latent",
        ("autoencoder", "auto-encoder"),
    ]),
    ("mission 4 — the guidance scale trades diversity for quality", "t04-guidance.md", [
        "0.820", "0.616", "0.302", "0.116",
        "5.02", "6.88", "8.94", "8.20",
        "saturated",
        "diversity",
    ]),
    ("mission 5 — the benchmark is the unit test of a line", "t05-unit-test.md", [
        ("re", r"\d{4}-\d{2}-\d{2}-offer-page-planted"),
        "check_old_refs.py",
        "exit=1",
        "2490",
        ("prices_us_2026-05", "2026-05"),
        ("every single time", "every time", "100%"),
        ("reviewer", "human gate"),
    ]),
    ("mission 7 — the latency budget of a voice agent", "t07-latency.md", [
        "485", "225", "710", "15", "500", "210",
        ("29.6%", "30%"),
        "0.5",
        "300 ms",
    ]),
    ("mission 9 — slop is the mean", "t09-mean.md", [
        ("7 of 10", "7/10"),
        "Introducing",
        ("10 of 10", "10/10", "all 10"),
        ("no single digit", "not one", "not a single digit", "no digit"),
        "Atlas Digital Air Fryer 5 L",
        ("2,990 USD", "2990 USD", "2,990", "2990"),
        "Source: company/prices_us.csv",
    ]),
    ("mission 11 — the brand is a checkable spec", "t11-brand.md", [
        "tone.md",
        "12,000",
        ("2 sentences over 25 words", "2 sentence(s) over 25 words"),
        ("violations: 5", "5 violations"),
        ("violations: 0", "0 violations"),
        "Source: company/prices_us.csv",
        "kitchen-small",
        ("checks/", "the gate"),
    ]),
    ("mission 13 — the slop tells", "t13-tells.md", [
        "7",
        "gradient",
        "italic",
        ("Scroll to explore", "scroll to explore"),
        ("letter-spaced", "letter-spacing"),
        "logo",
        "emoji",
        "blob",
        ("references", "screenshots", "reference", "screenshot"),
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
        print("usage: python3 check_s10.py <your s10 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s10 folder first." % folder)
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
        print("all seven missions PASS — session 10 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
