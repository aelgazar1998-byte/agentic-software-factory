#!/usr/bin/env python3
"""Session 05 scorer — cost and tokens.

Usage: python3 check_s05.py <s05 folder>
Each deliverable must exist and hold the numbers/phrases of its Answer standard.
Exit 0 only if every mission passes; exit 1 on a missing or empty folder.
"""
import os, re, sys

def norm(s):
    return re.sub(r"[\s,`]+", "", s).lower()

# mission deliverable -> required normalized substrings (from the Answer standards)
CHECKS = [
    ("mission 1 — steps", "t01-steps.md",
     ["17", "513.19", "log.jsonl", "2026-12-03-offer-page-1", "rejected"]),
    ("mission 2 — call drivers", "t02-call-drivers.md",
     ["12", "342200", "309100", "90.33", "0.2595", "1.0941", "4.22"]),
    ("mission 4 — tiers", "t04-tiers.md",
     ["3000", "cheap tier", "mid tier", "strong tier", "limited", "unlimited",
      "analyst", "brief-check", "reviewer", "must differ from writer"]),
    ("mission 5 — team bill", "t05-team-bill.md",
     ["512.8", "1001.3", "1.95", "1/3", "0/3"]),
    ("mission 9 — cache prefix", "t09-cache-prefix.md",
     ["0.00", "97.53", "2.5500", "0.4170", "6.12", "last message"]),
    ("mission 10 — trim once", "t10-trim-once.md",
     ["6400", "1600", "4800", "75.0", "4800 characters removed"]),
    ("mission 10 — trimmed file", "t10-trimmed.txt",
     ["4800 characters removed"]),
    ("mission 16 — delegation bill", "t16-delegation-bill.md",
     ["180000", "2700000", "15.0", "0.81", "12.96"]),
    ("mission 19 — brief map", "t19-brief-map.md",
     ["a publish-ready offer page for one product", "must match the company files",
      "company/prices_us.csv", "no publishing tool at all", "at most 3 rounds",
      "v1.md", "goal", "why", "where", "forbidden", "reply", "stop", "never the review"]),
]

def main():
    if len(sys.argv) < 2:
        print("FAIL no folder given — usage: python3 check_s05.py <s05 folder>")
        return 1
    folder = sys.argv[1]
    if not os.path.isdir(folder):
        print("FAIL folder not found: %s" % folder)
        return 1
    files = [f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))]
    if not files:
        print("FAIL folder is empty: %s" % folder)
        return 1
    fails = 0
    for name, fname, req in CHECKS:
        path = os.path.join(folder, fname)
        if not os.path.exists(path):
            print("FAIL %s — missing file %s" % (name, fname))
            fails += 1
            continue
        content = norm(open(path, encoding="utf-8", errors="replace").read())
        missing = [r for r in req if norm(r) not in content]
        if missing:
            print("FAIL %s — missing: %s" % (name, ", ".join(missing)))
            fails += 1
        else:
            print("PASS %s (%s)" % (name, fname))
    print("%d/%d checks passed" % (len(CHECKS) - fails, len(CHECKS)))
    return 1 if fails else 0

if __name__ == "__main__":
    sys.exit(main())
