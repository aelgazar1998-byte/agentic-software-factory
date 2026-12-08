#!/usr/bin/env python3
"""Practice tool for session 11, mission 1 — scan every runs/*/log.jsonl against
the delivery contract written in CLAUDE.md:

    "who, to, what, why, the result, the seconds"

PRACTICE TOOL - invented for training (session 11 of the Atlas Home course).
It only reads; it never writes.

Usage (from the repo root):
    python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py
    python3 sessions/11-interfaces-structured-outputs-mcp/tools/scan_logs.py <path to one folder with log.jsonl>
"""
import glob
import json
import os
import sys

CORE = ["who", "to", "what", "why", "result", "seconds"]


def scan_one(path, root):
    n = miss = bad = 0
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        n += 1
        try:
            rec = json.loads(line)
        except ValueError:
            bad += 1
            continue
        if not isinstance(rec, dict) or any(k not in rec for k in CORE):
            miss += 1
    return n, miss, bad


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    if os.path.isfile(root):
        targets = [root]
        label = os.path.dirname(root) or "."
    else:
        targets = sorted(glob.glob(os.path.join(root, "runs", "*", "log.jsonl")))
        label = None
    total = ok = bad = miss = 0
    keys = set()
    for fp in targets:
        n, m, b = scan_one(fp, root)
        total += n
        miss += m
        bad += b
        for line in open(fp, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                keys.update(json.loads(line).keys())
            except ValueError:
                pass
        if label is None:
            rel = os.path.relpath(fp, root)
            print("%s: %d lines, %d missing a contract key, %d bad JSON" % (rel, n, m, b))
    print("files=%d total_lines=%d bad_json=%d missing_contract_key=%d"
          % (len(targets), total, bad, miss))
    print("contract keys (from CLAUDE.md): " + ", ".join(CORE))
    print("all keys seen in the logs: " + ", ".join(sorted(keys)))


if __name__ == "__main__":
    main()
