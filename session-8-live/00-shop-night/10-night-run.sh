#!/bin/bash
# 10-night-run.sh -- 10 new jobs run alone at high speed, then the morning report
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("factory.db", timeout=15)
tasks = [("count the open orders", .3, 0), ("write the morning note", .2, 0),
         ("count the refunds", .3, 0), ("check the stock list", .3, 0),
         ("sum the day sales", .3, 0), ("update the tags", .3, 1),
         ("count the customers", .3, 0), ("write the log line", .2, 0),
         ("check the backups", .3, 0), ("close the register", .2, 0)]
rows = [(100 + i, t, "script", s, f) for i, (t, s, f) in enumerate(tasks, start=1)]
rows.append((111, "approve the $320 refund for order 9", "human", 0, 0))
c.executemany("insert into jobs values(?,?,?,?,?,'waiting',0,'')", rows)
c.commit()
print(f"{len(rows)} new jobs were added. The worker runs alone now -- no Enter needed.")
PY
python3 worker.py --night > worker.log 2>&1
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("file:factory.db?mode=ro", uri=True)
q = lambda s: c.execute(s).fetchone()[0]
done = q("select count(*) from jobs where state='done'")
person = q("select count(*) from jobs where state='human'")
retried = q("select count(*) from events where what like '%failed once%'")
calls = q("select count(*) from results where output like '%(written by the real AI)%'")
todo = c.execute("select title from jobs where state='human' limit 1").fetchone()
print("MORNING REPORT -- the shop was closed, the factory worked alone.")
print(f"jobs done: {done}")
print(f"stopped for a person: {person}")
print(f"failed and tried again: {retried}")
print(f"AI calls: {calls} -- example price at one demo cent per call: ${calls * 0.01:.2f}")
if todo:
    print(f"The one thing a person must do today: decide -- {todo[0]}.")
else:
    print("The one thing a person must do today: check why order 3 was refunded twice.")
PY
