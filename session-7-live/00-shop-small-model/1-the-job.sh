#!/bin/bash
# 1-the-job.sh -- five messages from the shop, and the code a person wrote on each.
cd "$(dirname "$0")" || exit 1
. ./common.sh
"$PY" - <<'PY'
import json


def cut(m, n=64):
    if len(m) <= n:
        return m
    return m[:m.rfind(" ", 0, n - 3)] + "..."


print("A code is a short name for one kind of problem. A person writes it on each message.")
print("The shop and its messages are made up for this lesson; a script writes them.")
print()
rows = [json.loads(l) for l in open("data/train.jsonl")]
rows = rows[::40][:5]
for r in rows:
    m = r["prompt"]
    m = cut(m[m.find("Message: ") + len("Message: "):])
    print(f'  "{m}"')
    print(f'      -> the person wrote: {r["completion"].replace("<|im_end|>", "")}')
print()
print("Writing codes by hand works, but it is slow. The shop wants the computer to do it.")
PY
