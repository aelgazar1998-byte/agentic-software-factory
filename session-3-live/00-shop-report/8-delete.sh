#!/bin/bash
# 8-delete.sh -- what if the AI asks to delete the orders? We send that request through the same door.
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
from agent import run_sql
import json
count = lambda: json.loads(run_sql("SELECT count(*) FROM orders"))[0][0]
print("Orders before:", count())
print("\n  request:  DELETE FROM orders")
print("  database:", run_sql("DELETE FROM orders"))
print("\nOrders now:   ", count())
PY
rm -rf __pycache__
