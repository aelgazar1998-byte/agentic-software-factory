#!/usr/bin/env python3
"""Session 07 scorer — security and permissions.

Usage: python3 check_s07.py <s07 folder>
Each deliverable must exist and hold the numbers/phrases of its Answer standard.
Exit 0 only if every mission passes; exit 1 on a missing or empty folder.
"""
import os, re, sys

def norm(s):
    return re.sub(r"[\s,`]+", "", s).lower()

# mission deliverable -> required normalized substrings (from the Answer standards)
CHECKS = [
    ("mission 1 — credentials vs intent", "t01-credentials-intent.md",
     ["t-3051", "promised 30 days", "window is 7 days", "personal-care",
      "valid credential", "invalid intent", "script catches it"]),
    ("mission 2 — four steps", "t02-four-steps.md",
     ["12", "4", "83103", "who", "result", "7 passed", "4 sent", "1 waiting",
      "sha256", "no identity"]),
    ("mission 3 — operator/authorizer", "t03-operator-authorizer.md",
     ["waiting for human approval", "nothing leaves without it",
      "explicit yes", "approve its own gate", "operator", "authorizer",
      "decision", "who approved"]),
    ("mission 4 — ceiling layers", "t04-ceiling-layers.md",
     ["a promise does not create policy", "supervisor", "credential",
      "agent policy", "live policy", "30-7=23", "minimum"]),
    ("mission 5 — empty filter", "t05-empty-filter.md",
     ["60 total", "12 intended", "60 targeted", "8 training jobs",
      "3 without checkpoint", "6 teams hit", "budget"]),
    ("mission 6 — budget not token", "t06-budget-not-token.md",
     ["tools:read,bash", "tools:read,write,edit,bash", "boolean",
      "how much", "how fast", "undo", "who watches", "atmost3rounds"]),
    ("mission 7 — asymmetric verbs", "t07-asymmetric-verbs.md",
     ["2490", "prices/prices_us_2026-05.csv", "--planted", "pass",
      "loud", "silent", "check_old_refs", "check_numbers",
      "approve its own gate", "did not run or open"]),
    ("mission 10 — door not prompt", "t10-door-not-prompt.md",
     ["outside company/", "status=old", "the file does not exist",
      "73", "75", "83", "deterministic", "defense in depth"]),
]

def main():
    if len(sys.argv) < 2:
        print("FAIL no folder given — usage: python3 check_s07.py <s07 folder>")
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
