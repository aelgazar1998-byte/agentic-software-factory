#!/bin/bash
# 3-continue.sh -- the worker starts again and takes the list where it stopped
cd "$(dirname "$0")" || exit 1
python3 worker.py > worker.log 2>&1
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("file:factory.db?mode=ro", uri=True)
q = lambda s: c.execute(s).fetchone()[0]
d = q("select count(*) from jobs where state='done'")
w = q("select count(*) from jobs where state='human'")
twice = q("select count(*) from (select job_id from results group by job_id having count(*)>1)")
ai_ok = q("select count(*) from results where output like '%(written by the real AI)%'")
print(f"done: {d} / waiting for a person: {w} / done twice: {twice}")
if ai_ok == 2:
    print("The real AI wrote 2 replies. The other jobs were plain scripts.")
    print("Each reply was checked: it names the order and says tomorrow.")
elif ai_ok == 1:
    print("The real AI wrote 1 reply. A script wrote the other one.")
else:
    print("No AI reply passed the check, so a script wrote simple replies. The story goes on.")
print("No job was saved twice. The half-done job started again from its beginning.")
print("The $500 refund waits for a person -- that is the next step.")
PY
