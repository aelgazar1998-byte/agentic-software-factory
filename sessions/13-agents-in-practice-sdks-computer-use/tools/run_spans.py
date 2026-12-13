#!/usr/bin/env python3
"""Read one run folder as a checkpoint record (session 13, mission 3).

Usage: python3 run_spans.py runs/<date>-<line>-<n>

Prints the log spans (who handed what to whom, measured seconds, exit codes),
the measured role seconds with their total, and the gate lines - the approval
that stops the run from leaving without a human yes. Read-only.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT


def main():
    if len(sys.argv) != 2:
        print("usage: python3 run_spans.py runs/<date>-<line>-<n>")
        return 1
    run = sys.argv[1].rstrip("/")
    log_path = os.path.join(ROOT, run, "log.jsonl")
    gate_path = os.path.join(ROOT, run, "gate.md")
    for p in (log_path, gate_path):
        if not os.path.isfile(p):
            print("FAIL - %s is missing (not a complete run folder?)" % p)
            return 1

    rows = [json.loads(l) for l in open(log_path, encoding="utf-8")]
    print("run folder:", run)
    print("log spans:", len(rows))
    print("who -> to | what | seconds | exit_code")
    for r in rows:
        print("%s -> %s | %s | %s | %s" % (r.get("who"), r.get("to"),
                                           r.get("what"), r.get("seconds"),
                                           r.get("exit_code")))
    measured = [(r["who"], r["seconds"]) for r in rows if r.get("seconds", 0) > 1]
    total = sum(s for _, s in measured)
    print("measured role seconds (spans over 1s): %s = %.2f" % (
        " + ".join("%s %s" % (w, ("%.2f" % s)) for w, s in measured), total))

    print()
    for line in open(gate_path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.strip():
            print("gate.md |", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
