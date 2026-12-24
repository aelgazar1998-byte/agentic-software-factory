#!/bin/bash
# 1-jobs.sh -- the 10 jobs of the night, waiting in the queue
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("file:factory.db?mode=ro", uri=True)
n = c.execute("select count(*) from jobs").fetchone()[0]
print(f"THE NIGHT LIST -- the shop is closed, {n} jobs wait in the queue.")
print("QUEUE: the line of jobs that wait for a free worker. First in, first served.")
print()
print("no  kind    job")
for i, t, k in c.execute("select id, title, kind from jobs order by id"):
    print(f"{i:<3} {k:<7} {t}")
print()
print("The workers tonight are scripts, not AI models. Jobs 2 and 5 call the real AI.")
PY
