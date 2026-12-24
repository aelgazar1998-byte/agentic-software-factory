#!/bin/bash
# 2-model-before.sh -- the small model, before any training, on the 40 locked messages.
cd "$(dirname "$0")" || exit 1
. ./common.sh
. ./ai.sh
rm -f out/score2.json
ai_run eval --prompt short --data data/locked_test.jsonl --out out/score2.json || true
"$PY" - <<'PY'
import json
try:
    s = json.load(open("out/score2.json"))
except OSError:
    print("The model gave no score here, so this step goes on without a number.")
    print("It needs the GPU of a Mac with Apple silicon, and the model did not start here.")
    print("On such a Mac it runs the 40 locked messages and counts the right ones.")
    print("Wherever it runs, it runs on that machine. Nothing is sent outside.")
    raise SystemExit(0)
print(f"Right answers: {s['score']} of {s['total']}, with just the list of codes.")
print(f"That took {s['seconds']} seconds for 40 messages.")
if s["weird"]:
    print(f"On {s['weird']} messages it answered with words that are not codes. The story goes on.")
print("A locked test is a set kept in a drawer: the model never practices on it.")
print("The model runs on this machine. Nothing is sent outside.")
PY
