#!/usr/bin/env python3
"""Score the session 18 missions.

Usage: python3 check_s18.py <path-to-your-s18-folder>

Reads the deliverable files the exercise names (s18/t01-public-bucket.md, ...)
and checks each one holds the numbers and phrases its Answer standard requires.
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
    ("mission 1 — what a public bucket would leak", "t01-public-bucket.md", [
        "24",
        "3",
        "401",
        "unit_cost_usd",
        "120",
        "1800",
        "email",
        "company_door",
    ]),
    ("mission 2 — IDOR: authenticated is not authorized", "t02-idor.md", [
        "60",
        "17",
        "9",
        "4",
        "allowed",
        ("authentication", "authenticated"),
        "authorization",
    ]),
    ("mission 3 — passwords: the rules and the storage", "t03-passwords.md", [
        "24",
        ("15", "fifteen"),
        "9",
        "14",
        "argon2id",
        "m=19456,t=2,p=1",
        "64",
        ("rotation", "rotate"),
        ("breach", "breached"),
        ("security question", "security questions"),
    ]),
    ("mission 4 — credential stuffing and the multiplier", "t04-stuffing.md", [
        ("1,200", "1200"),
        "312",
        ("1,164", "1164"),
        "36",
        "30",
        ("9,795", "9795"),
        ("9,825", "9825"),
        ("second factor", "2FA"),
    ]),
    ("mission 5 — the JWT: signed, not secret", "t05-jwt.md", [
        "HS256",
        "none",
        "customer",
        "admin",
        "C-104",
        "2026-12-31",
        "43",
        ("not encrypted", "signed, not encrypted"),
        ("verify", "verification"),
        ("parse", "decode"),
        ("server-side", "server side", "server"),
    ]),
    ("mission 6 — paid access: the webhook that lies", "t06-webhooks.md", [
        "37",
        "28",
        "4",
        "5",
        "9",
        "evt_ref_0003",
        "149.00",
        "signature",
        ("idempoten", "same result"),
    ]),
    ("mission 7 — the injection trio and their fixes", "t07-injection.md", [
        "Atlas Proto Fryer (internal)",
        "999.00",
        "ATLAS-PRACTICE-SECRET-001",
        ("&lt;img", "&amp;lt;img"),
        ("parameterized", "parameterized query", "bound parameter"),
        ("os.path.basename", "basename"),
        "html.escape",
        "hidden = 0",
        ("FileNotFoundError", "exit 1", "exit=1"),
    ]),
    ("mission 8 — generated work is guilty until verified", "t08-planted.md", [
        "8007",
        "3007",
        ("exit 1", "exit=1", "FAIL"),
        "--planted",
        "PASS",
        "bad-number",
        ("rejected by design", "output rejected"),
        ("verify", "verified", "verification"),
        ("wants to see", "own work", "its own work", "not flag"),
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
        print("usage: python3 check_s18.py <your s18 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s18 folder first." % folder)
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
        print("all eight missions PASS — session 18 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
