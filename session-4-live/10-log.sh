#!/bin/bash
# 10-log.sh -- the gateway wrote one log line for every call it got; read them and count
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import json, os
lines = []
if os.path.exists("gateway/log.txt"):
    lines = [json.loads(l) for l in open("gateway/log.txt").read().splitlines() if l.strip()]
print("THE LOG. The door wrote one line for every call it got since step 7:")
if not lines:
    print("  (the log is empty)")
for l in lines:
    print(f"  {l['time']}  {l['decision']:8} {l['tool']:11} {l['about']}")
    print(f"            who: {l['who']}   why: {l['why']}")
r = sum(1 for l in lines if l["decision"] == "REFUSED")
a = sum(1 for l in lines if l["decision"] == "ALLOWED")
print(f"Calls in the log: {len(lines)} (refused {r}, allowed {a}).")
print("Each of these was checked and written down before the server could run it.")
print("Steps 1, 4 and 5 went straight to the server: no rules, no log line.")
PY
