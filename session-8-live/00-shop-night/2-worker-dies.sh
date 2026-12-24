#!/bin/bash
# 2-worker-dies.sh -- start the worker, stop it for real in the middle of job 4
cd "$(dirname "$0")" || exit 1
python3 worker.py > worker.log 2>&1 &
WPID=$!
for _ in $(seq 1 400); do
  grep -q "working on job 4" worker.log 2>/dev/null && break
  kill -0 "$WPID" 2>/dev/null || break
  sleep 0.5
done
sleep 0.3
kill -9 "$WPID" 2>/dev/null
wait "$WPID" 2>/dev/null
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("file:factory.db?mode=ro", uri=True)
q = lambda s: c.execute(s).fetchone()[0]
run = q("select coalesce(min(id), 0) from jobs where state='running'")
d = q("select count(*) from jobs where state='done'")
h = q("select count(*) from jobs where state='running'")
w = q("select count(*) from jobs where state='waiting'")
if run:
    print(f"The worker was stopped for real (kill -9) in the middle of job {run}.")
else:
    print("The worker was stopped for real (kill -9).")
print(f"done: {d}   half done: {h} (the job left running when the worker died)")
print(f"still waiting: {w}")
print("No work was lost: the list lives in the database, not in the worker.")
PY
