#!/bin/bash
# 8-same-exam.sh -- the same 40 locked messages, the short prompt of step 2, now trained.
cd "$(dirname "$0")" || exit 1
. ./common.sh
. ./ai.sh
if [ ! -e adapter/adapters.safetensors ] && ! ls adapter/*.safetensors >/dev/null 2>&1; then
  echo "No added part found, so there is no score this time."
  echo "Step 6 makes it: training on the GPU of a Mac with Apple silicon."
  echo "The story goes on."
  exit 0
fi
rm -f out/score8.json
ai_run eval --prompt short --adapter adapter --data data/locked_test.jsonl --out out/score8.json || true
"$PY" - <<'PY'
import json
try:
    s = json.load(open("out/score8.json"))
except OSError:
    print("The model gave no score here, so this step goes on without a number.")
    print("It needs the GPU of a Mac with Apple silicon, and the model did not start here.")
    print("On such a Mac the same exam as step 2 runs with the trained part on.")
    print("Nothing changed except the small added part from step 6.")
    raise SystemExit(0)
line = f"After training: {s['score']} of {s['total']} right, with the short prompt of step 2."
try:
    s2 = json.load(open("out/score2.json"))
    line += f"  Before: {s2['score']} of {s2['total']}."
    print(line)
    print(f"The added part lifted it by {s['score'] - s2['score']} answers, same exam, same words.")
except OSError:
    print(line)
if s["weird"]:
    print(f"On {s['weird']} messages it answered with words that are not codes. The story goes on.")
print("Nothing changed except the small added part from step 6.")
PY
