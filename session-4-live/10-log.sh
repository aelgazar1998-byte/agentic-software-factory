#!/bin/bash
# 10-log.sh -- the gateway wrote one log line for every call; read them and count
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import os
lines = []
if os.path.exists("gateway/log.txt"):
    lines = [l for l in open("gateway/log.txt").read().splitlines() if l.strip()]
print("THE LOG. The gateway wrote one line for every call since step 7:")
if not lines:
    print("  (the log is empty)")
for l in lines:
    t = l.split()
    rest = " ".join(t[3:]) if len(t) > 3 else "-"
    print(f"  {t[0]:8} who: {t[1]}  tool: {t[2]}  {rest}")
r = sum(1 for l in lines if l.startswith("REFUSED"))
a = sum(1 for l in lines if l.startswith("ALLOWED"))
print(f"Calls in the log: {len(lines)} (refused {r}, allowed {a}).")
print("Every call was checked against the rules before the server ever saw it.")
PY
