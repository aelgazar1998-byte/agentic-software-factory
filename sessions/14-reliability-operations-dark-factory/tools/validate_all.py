#!/usr/bin/env python3
"""Session 14, mission 6 - run the mold over every recorded part: sampling, not a boolean.

Usage: python3 sessions/14-reliability-operations-dark-factory/tools/validate_all.py [runs-folder]

Runs checks/check_run.py (the same command /check wraps) over every folder in
runs/ and prints one verdict line per part plus the summary: how many pass, how
many fail, the pass rate, and a Wilson 95% interval - the error bars the dark
factory puts around a validation rate instead of one pass/fail. Pure stdlib;
run from the repo root.
"""
import math
import os
import subprocess
import sys


def wilson(passed, n, z=1.96):
    p = passed / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return center - half, center + half


def main():
    runs = sys.argv[1] if len(sys.argv) > 1 else "runs"
    if not os.path.isdir(runs):
        print("no %s folder here - run from the repo root" % runs)
        return 1
    folders = sorted(d for d in os.listdir(runs)
                     if os.path.isdir(os.path.join(runs, d)) and not d.startswith("."))
    passed, failed = 0, 0
    for d in folders:
        p = subprocess.run([sys.executable, os.path.join("checks", "check_run.py"),
                            os.path.join(runs, d)], capture_output=True, text=True)
        ok = p.returncode == 0
        passed += ok
        failed += not ok
        print("%s - %s" % ("PASS" if ok else "FAIL", d))
    n = passed + failed
    rate = 100.0 * passed / n
    lo, hi = wilson(passed, n)
    print("")
    print("the mold (check_run.py) over %d recorded parts: PASS %d | FAIL %d"
          " | pass rate %.1f%%" % (n, passed, failed, rate))
    print("error bars (Wilson 95%% interval): %.1f%% - %.1f%% - a rate with a"
          " range, not one boolean" % (lo * 100, hi * 100))
    print("the error signal e(t) = %.1f%% of parts fail the mold as they stand -"
          " this number is what a closed loop would drive down"
          % (100.0 * failed / n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
