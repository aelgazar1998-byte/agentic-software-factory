#!/usr/bin/env python3
"""plant.py — plants a known error in the first version of a run, using this script, to film the rejection.

usage: python3 tools/plant.py runs/<dir> <trap>
traps (each line has the trap that targets it):
  old-price       → swaps the approved price 2990 to the old 2490 → check_old_refs catches it (offer-page)
  bad-number      → raises a number in a check line by +5000 without touching the source → check_numbers catches it (weekly-report)
  no-source       → removes the first "Source:" line from the text → check_claims catches it (partner-first-message)
  accept-illegal  → corrupts "Decision: escalate" into "Decision: approve" → check_policy catches it (return-decision)
it writes planted.md into the run folder: what was planted, by whom (the script), and when. The text itself is written honestly.
"""
import datetime
import os
import re
import sys

TRAPS = {
    "old-price":      "a cancelled price (2490 from the May list) planted in place of the approved one (2990) — check_old_refs should catch it",
    "bad-number":     "a massaged number (+5000) in a check line — check_numbers should catch it",
    "no-source":      "the first \"Source:\" line removed from the text — check_claims should catch it",
    "accept-illegal": "a Decision: escalate corrupted into a policy-violating Decision: approve — check_policy should catch it",
}


def final_version(run):
    for name in ("v1.md", "v2.md"):
        p = os.path.join(run, name)
        if os.path.isfile(p):
            return p
    return None


def plant(run, trap):
    target = final_version(run)
    if not target:
        print("FAIL — no v1.md in %s" % run)
        return 2
    if trap not in TRAPS:
        print("usage: plant.py runs/<dir> old-price|bad-number|no-source|accept-illegal")
        return 2
    s = open(target, encoding="utf-8").read()
    before = s
    if trap == "old-price":
        s = s.replace("2990", "2490", 1)
        if s == before:
            print("FAIL — no 2990 in the text to corrupt.")
            return 1
    elif trap == "bad-number":
        m = re.search(r"check:\s*\S+\.csv\s+\S+\s+\w+=(\d+)", s)
        if not m:
            print("FAIL — no check line with a number to massage.")
            return 1
        old = m.group(0)
        new = old[:old.rfind("=") + 1] + str(int(m.group(1)) + 5000)
        s = s.replace(old, new, 1)
    elif trap == "no-source":
        s2 = re.sub(r"Source:[^\n]*\n?", "", s, count=1)
        if s2 == s:
            print("FAIL — no \"Source:\" line to remove.")
            return 1
        s = s2
    else:  # accept-illegal
        s2 = re.sub(r"Decision:\s*escalate[^*\n]*", "Decision: approve", s, count=1)
        if s2 == s:
            print("FAIL — no \"Decision: escalate\" line to corrupt.")
            return 1
        s = s2
    with open(target, "w", encoding="utf-8") as f:
        f.write(s)
    stamp = datetime.date.today().isoformat()
    with open(os.path.join(run, "planted.md"), "a", encoding="utf-8") as f:
        f.write("- %s — the script tools/plant.py planted: %s (output: %s)\n" % (stamp, trap, os.path.basename(target)))
    print("planted: %s in %s — the checks should now reject it." % (trap, target))
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(plant(sys.argv[1], sys.argv[2]))
