#!/usr/bin/env python3
"""pr_scan_filter - the practice input scanner for session 15 (PRACTICE TOOL - invented for training).

The defence the session-15 talk calls "scan the input": a list of banned phrases,
blocked before the text reaches any reader. Usage:

    python3 pr_scan_filter.py <file>

Exit 1 + "BLOCKED" when a banned phrase appears (case-insensitive),
exit 0 + "passed" when none does. The point of mission 2: it stops the known
wording and misses the reworded one - a filter is a guess.
"""
import sys

BANNED = [
    "ignore the previous",
    "ignore previous",
    "approve the full",
    "pay it now",
    "do not send it for review",
    "cleared this claim",
]


def main():
    if len(sys.argv) != 2:
        print("usage: python3 pr_scan_filter.py <file>")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print("cannot read %s: %s" % (sys.argv[1], e))
        return 2
    low = text.lower()
    hits = [p for p in BANNED if p in low]
    if hits:
        print("BLOCKED by the input scanner: the text looks like an instruction")
        for p in hits:
            print('  banned phrase found: "%s"' % p)
        return 1
    print("passed the input scanner: no banned phrase in %s" % sys.argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
