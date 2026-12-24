#!/bin/bash
# 3-better-prompt.sh -- the same 40 messages, but the prompt now explains each code.
cd "$(dirname "$0")" || exit 1
. ./common.sh
. ./ai.sh
rm -f out/score3.json
ai_run eval --prompt full --data data/locked_test.jsonl --out out/score3.json || true
"$PY" - <<'PY'
import json
try:
    s = json.load(open("out/score3.json"))
except OSError:
    print("The model gave no score here, so this step goes on without a number.")
    print("It needs the GPU of a Mac with Apple silicon, and the model did not start here.")
    print("On such a Mac it prints the right answers and the tokens in the prompt.")
    print("No training here. This is the honest rival of training.")
    raise SystemExit(0)
line = f"With the meanings in the prompt: {s['score']} of {s['total']} right."
try:
    s2 = json.load(open("out/score2.json"))
    line += f"  Before it was {s2['score']} of {s2['total']}."
except OSError:
    pass
print(line)
print(f"Prompt size: about {s['prompt_tokens']} tokens per message.")
try:
    print(f"That is {s['prompt_tokens'] - s2['prompt_tokens']} more tokens than the short prompt of step 2.")
except (OSError, NameError, KeyError):
    pass
print("A token is a small piece of a word. More tokens: slower and costlier, every message.")
print("No training here. This is the honest rival of training.")
PY
