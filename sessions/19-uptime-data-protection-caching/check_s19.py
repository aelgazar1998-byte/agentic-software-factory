#!/usr/bin/env python3
"""Score the session 19 missions.

Usage: python3 check_s19.py <path-to-your-s19-folder>

Reads the deliverable files the exercise names (s19/t01-uptime-slo.md, ...)
and checks each one holds the numbers and phrases its Answer standard
requires. Prints PASS or FAIL per mission. Exit 0 only if every mission
passes; exit 1 if the folder is missing, empty, or any mission fails.

Every requirement below comes from a script or tool actually run on the repo
files and on the clearly marked practice files (see SOLUTION/README.md for
the exact commands and outputs).
"""
import os
import re
import sys

# Each requirement is a string that must appear, a tuple of accepted
# alternatives, ("re", pattern) for a required regex, or ("count_re", pattern, n)
# for a regex that must occur at least n times.
MISSIONS = [
    ("mission 1 — uptime says nothing", "t01-uptime-slo.md", [
        "26",
        "18",
        "8",
        "check_run.py",
        ("exit=1", "exit 1"),
        ("FAIL — the run is incomplete or the output is rejected:",
         "the run is incomplete or the output is rejected"),
        "100%",
        ("old data in the output", "planted"),
    ]),
    ("mission 2 — the edge absorbs the flood", "t02-edge-limits.md", [
        "40",
        "15",
        "25",
        "429",
        ("3 distinct", "3 IPs", "three"),
        "/login",
        "203.0.113.40",
        "edge",
        "no",
    ]),
    ("mission 3 — rate limit by user, not by IP", "t03-token-bucket.md", [
        "48",
        "innocent",
        "token bucket",
        "alice",
        "28",
        "5",
        ("0", "zero"),
        "dave",
    ]),
    ("mission 4 — the pool math", "t04-pool-size.md", [
        "640",
        "209",
        "3.06",
        "Little",
        "5",
        "200",
        "25",
        "156",
        ("cores", "Hikari"),
    ]),
    ("mission 5 — the four cache layers", "t05-cache-layers.md", [
        "60",
        "20",
        "18",
        "12",
        "10",
        "16.7",
        "304",
        ("If-None-Match", "ETag"),
        "stale",
        "TTL",
    ]),
    ("mission 6 — web cache deception", "t06-cache-deception.md", [
        "X-Cache",
        ("MISS (stored)", "stored"),
        "HIT",
        "BYPASS",
        "private, no-store",
        "extension",
        ("no sign-in", "zero authentication", "0 authentication"),
        ("response header", "headers"),
        ("never from the URL", "not from the URL", "never the URL"),
    ]),
    ("mission 7 — the restore drill", "t07-restore-drill.md", [
        ("re", r"version one"),
        ("re", r"version two"),
        ("count_re", r"[0-9a-f]{64}", 2),
        ("new folder", "new directory", "fresh folder"),
        ("no overwrite", "without overwrite", "nothing was overwritten",
         "not overwritten", "never over the working copy"),
        "3-2-1",
        "offsite",
        "sync",
    ]),
    ("mission 8 — no secrets in the code, safe logs", "t08-secrets-logs.md", [
        "76",
        "337",
        "33",
        "rejected",
        (".env", "env file"),
        ".gitignore",
        "log.jsonl",
        "old data in the output",
        ("old-price", "planted"),
    ]),
]


def met(text, req):
    if isinstance(req, tuple) and req and req[0] == "re":
        return re.search(req[1], text) is not None
    if isinstance(req, tuple) and req and req[0] == "count_re":
        return len(re.findall(req[1], text)) >= req[2]
    if isinstance(req, tuple):
        return any(alt in text for alt in req)
    return req in text


def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_s19.py <your s19 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL — no folder at %s — make your s19 folder first." % folder)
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
            r[1] if isinstance(r, tuple) and r[0] in ("re", "count_re") else
            " or ".join(r) if isinstance(r, tuple) else r
            for r in reqs if not met(text, r)
        ]
        if missing:
            print("FAIL — %s (%s): missing %s" % (title, fname, ", ".join(missing)))
            all_ok = False
        else:
            print("PASS — %s (%s)" % (title, fname))
    if all_ok:
        print("all eight missions PASS — session 19 done.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
