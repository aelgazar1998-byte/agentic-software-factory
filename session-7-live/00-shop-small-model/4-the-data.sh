#!/bin/bash
# 4-the-data.sh -- what the shop wrote so the model can learn.
cd "$(dirname "$0")" || exit 1
. ./common.sh
"$PY" check_data.py report || true
"$PY" - <<'PY'
import json


def cut(m, n=60):
    if len(m) <= n:
        return m
    return m[:m.rfind(" ", 0, n - 3)] + "..."


rows = [json.loads(l) for l in open("data/train.jsonl")]
for r in [rows[0], rows[120], rows[240]]:
    m = r["prompt"]
    m = cut(m[m.find("Message: ") + 9:])
    print(f'  "{m}" -> {r["completion"]}')
print("Validation = messages the trainer scores itself on. It never learns from them.")
print("The 40 locked-test messages use sentence shapes the practice set never saw.")
PY
