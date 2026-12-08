#!/usr/bin/env python3
"""context_cost.py - put a number on "read everything" vs "carry the gist".

Part A: what one call to "read the whole company folder" would pull into the
        context window (every file under company/, bytes and ~tokens at
        4 characters per token - the usual estimate).
Part B: one recorded run of this repo as a trace - the data an agent like the
        vicious-loop example would pile up.
Part C: the high-signal set of that run (acceptance + numbers + gate) - what
        a summary must keep - as a share of the whole trace.

Usage: python3 tools/context_cost.py
"""
import os
import sys

from common import ROOT

RUN = os.path.join("runs", "2026-12-03-weekly-report-1")


def dir_stats(base):
    n = 0
    total = 0
    for r, _, files in os.walk(base):
        for f in files:
            n += 1
            total += os.path.getsize(os.path.join(r, f))
    return n, total


def main():
    n, total = dir_stats(os.path.join(ROOT, "company"))
    print("A) company/ - the whole folder in one context window:")
    print("   files: %d   bytes: %d   ~tokens (bytes/4): %d" % (n, total, total // 4))
    run = os.path.join(ROOT, RUN)
    files = []
    for f in sorted(os.listdir(run)):
        p = os.path.join(run, f)
        if os.path.isfile(p):
            files.append((f, os.path.getsize(p)))
    total_b = sum(b for _, b in files)
    print("B) one run as a trace - %s:" % RUN.replace(os.sep, "/"))
    for f, b in sorted(files, key=lambda x: -x[1]):
        print("   %-18s %6d bytes" % (f, b))
    print("   files: %d   bytes: %d   ~tokens: %d" % (len(files), total_b, total_b // 4))
    log_lines = sum(1 for _ in open(os.path.join(run, "log.jsonl"), encoding="utf-8"))
    print("   log.jsonl holds %d spans (one line per handoff)" % log_lines)
    keep = ["acceptance.md", "numbers.md", "gate.md"]
    kept = sum(b for f, b in files if f in keep)
    print("C) the high-signal set of the run (%s):" % ", ".join(keep))
    print("   bytes: %d of %d = %.1f%% of the trace" % (kept, total_b, 100.0 * kept / total_b))
    return 0


if __name__ == "__main__":
    sys.exit(main())
