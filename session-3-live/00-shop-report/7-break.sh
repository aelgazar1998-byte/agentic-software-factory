#!/bin/bash
# 7-break.sh -- someone swaps two digits in the answer by mistake
cd "$(dirname "$0")" || exit 1
[ -f answer.json ] || { echo "No answer yet. Run: bash 3-ask.sh"; exit 1; }
python3 - <<'PY'
import json
a = json.load(open("answer.json")); old = a["number"]
a["number"] = 545
json.dump(a, open("answer.json", "w"), indent=2)
print(f"Someone changed the answer: ${old} became $545")
print("It still looks like a normal number.")
PY
