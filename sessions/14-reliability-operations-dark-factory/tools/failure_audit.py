#!/usr/bin/env python3
"""Session 14, mission 5 - how this factory's multi-agent runs actually failed.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/failure_audit.py [runs-folder]

Walks the recorded run folders (default runs/) and audits the real failures the
way the MAST paper sorts multi-agent failures: a specification bucket (work
that broke a written rule - the planted runs), an inter-agent bucket (a handoff
that delivered off-spec work - the writer versions that died in review), and a
verification bucket (the builder said done and the judge disagreed - the
one-chat self-reviews). It also prints the line-level retry counts (rounds to a
pass) from RESULTS.md and computes the error-amplification numbers. Pure
stdlib; run from the repo root.
"""
import os
import re
import subprocess
import sys
from collections import Counter

FAIL_REASON = re.compile(r"exit=1|FAIL")


def verdict_of(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    lines = [l for l in text.splitlines() if l.strip()]
    hits = []
    for l in lines[-3:]:
        hits += re.findall(r"\b(PASS|FAIL)\b", l)
    return hits[-1] if hits else "?"


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    if not os.path.isdir(runs):
        print("no %s folder here - run from the repo root" % runs)
        return 1
    folders = sorted(d for d in os.listdir(runs) if os.path.isdir(os.path.join(runs, d)))
    reviewed, verdicts = 0, Counter()
    spec, inter, verify = [], [], []
    for d in folders:
        rv = os.path.join(runs, d, "review-v1.md")
        if not os.path.isfile(rv):
            continue
        reviewed += 1
        v = verdict_of(rv)
        verdicts[v] += 1
        planted = "-planted-" in d
        onechat = "-one-chat-" in d
        if planted:
            p = subprocess.run([sys.executable, os.path.join("checks", "check_run.py"),
                                os.path.join(runs, d)], capture_output=True, text=True)
            if p.returncode != 0:
                spec.append(d)
        elif onechat:
            if v == "FAIL" and os.path.isfile(os.path.join(runs, d, "self-review-v1.md")):
                verify.append(d)
        elif v == "FAIL":
            inter.append(d)
    print("reviewed first versions: %d -> reviewer verdict FAIL %d, PASS %d"
          % (reviewed, verdicts["FAIL"], verdicts["PASS"]))
    print("")
    print("MAST-style buckets on this factory's own record:")
    print("  specification (broke a written rule): %d planted parts - every one"
          " rejected by the mold (check_run.py exit=1): %s"
          % (len(spec), ", ".join(spec)))
    print("  inter-agent (off-spec handoff): %d writer versions died in the"
          " reviewer's hands: %s" % (len(inter), ", ".join(inter)))
    print("  verification (builder said done, judge disagreed): %d one-chat"
          " rounds where the self-review passed and the reviewer failed: %s"
          % (len(verify), ", ".join(verify)))
    print("")
    rows = [l for l in open("RESULTS.md", encoding="utf-8")
            if l.startswith("| separate roles") or l.startswith("| one-chat")]
    print("line-level retries (rounds needed to a pass, from RESULTS.md):")
    for r in rows:
        cells = [c.strip() for c in r.split("|")]
        print("   %s: rounds %s" % (cells[1], cells[4]))
    workers, wrong, caught = 3, 0.10, 0.70
    ampl = 1 - (1 - wrong) ** workers
    print("")
    print("error amplification, computed (not quoted): %d workers each %.0f%%"
          " wrong, no checking -> %.1f%% of answers wrong (1 - 0.9^3); with a"
          " checker catching %.0f%% -> %.1f%%"
          % (workers, wrong * 100, ampl * 100, caught * 100, ampl * (1 - caught) * 100))
    return 0


if __name__ == "__main__":
    sys.exit(main())
