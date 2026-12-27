#!/bin/bash
# 5-bad-data.sh -- someone ruins a copy of the practice set. The check must catch it.
cd "$(dirname "$0")" || exit 1
. ./common.sh
"$PY" - <<'PY'
import json
rows = [json.loads(l) for l in open("data/train.jsonl")]
bad_labels = ["ZZ-9", "REFUND", "RF-9", "DL-3", "99"]
for i, b in enumerate(bad_labels):
    rows[i * 7]["completion"] = b
for i in range(5):
    rows.append(dict(rows[100 + i * 13]))
with open("data/bad.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print("A copy now holds 5 wrong labels and 5 repeated lines. The same two checks as step 4:")
PY
"$PY" check_data.py audit data/bad.jsonl || true
