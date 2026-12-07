#!/usr/bin/env python3
"""Score the session 09 missions.

Usage: python3 check_s09.py <path-to-your-s09-folder>

Reads the deliverable files the exercise names (s09/t01-tokens.md, ...) and
checks each one holds the numbers and phrases its Answer standard requires.
Prints PASS or FAIL per mission. Exit 0 only if every mission passes;
exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a command actually run on the repo files
(see SOLUTION/README.md for the exact commands and outputs): the tokenizer
tool run on company/tone.md, the checks run on an invented report, the csv
counts of company/expenses.csv and company/support_tickets.csv, and the
size math in tools/edge_math.py.
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, or ("re", pattern) for a required regex.
MISSIONS = [
    ("mission 1 — the model sees IDs, not letters", "t01-tokens.md", [
        ("vocab size: 316", "316"),
        "505",
        "282",
        "1.77",
        ("probe tokens: 12", "12 tokens"),
        "'re'",
        ("100,277", "100277"),
        "IDs",
    ]),
    ("mission 2 — hallucinate on purpose, the tool catches it", "t02-hallucination.md", [
        "2000000",
        "1806200",
        "not derived from the file",
        "claim without a source",
        "context window",
        "parameters",
        "FAIL",
        "check_numbers",
    ]),
    ("mission 3 — one token cannot do arithmetic", "t03-thinking.md", [
        "1806200",
        "check: expenses.csv 2026-11 total_usd=1806200",
        "PASS",
        "script",
        ("not from your head", "from a script"),
    ]),
    ("mission 4 — choose the engine by the problem", "t04-model-choice.md", [
        "analyst", "writer", "brief-check", "reviewer", "tester",
        "cheap", "mid", "strong",
        ("3,000", "3000"),
        ("must differ", "must not review"),
        ("$0 per token"),
        ("moves up one tier", "up one tier"),
        ("no model in this repo is fine-tuned", "Nothing in this repo is fine-tuned",
         "is fine-tuned"),
    ]),
    ("mission 5 — open weights: what stays home", "t05-local-open.md", [
        "1800",
        "120",
        "email",
        ("$0 per token"),
        "analyst",
        "brief-check",
        ("air-gapped", "must not leave"),
        "reviewer",
        "weights",
        ("rent", "own"),
    ]),
    ("mission 6 — the on-device plan and the size math", "t06-finetune-edge.md", [
        "120",
        "kitchen-small",
        "57",
        "89",
        ("500", "500+"),
        "synthetic",
        "checked examples",
        "540.0",
        "135.0",
        "67.5",
        ("8 times smaller", "8x smaller"),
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
        print("usage: python3 check_s09.py <your s09 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s09 folder first." % folder)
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
        print("all six missions PASS — session 09 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
