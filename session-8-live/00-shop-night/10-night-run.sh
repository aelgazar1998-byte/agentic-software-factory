#!/bin/bash
# 10-night-run.sh -- 11 new jobs run alone at high speed, then the morning report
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
done = "select count(*) from jobs where state='done'"
retried = "select count(*) from events where what like '%failed once%'"
ai = "select count(*) from results where output like '%(written by the real AI)%'"
# tonight's jobs are numbers 101 to 111
night_done = q(done + " and id>100")
night_person = q("select count(*) from jobs where state='human' and id>100")
night_retried = q("select count(*) from events where what like 'job 1__ failed once%'")
night_ai = q(ai + " and job_id>100")
kept = q(ai)
todo = c.execute("select title from jobs where state='human' limit 1").fetchone()
print("MORNING REPORT -- the shop was closed, the worker ran alone.")
print("TONIGHT, the 11 new jobs:")
print(f"  done: {night_done}   stopped for a person: {night_person}   "
      f"failed and tried again: {night_retried}")
print(f"  AI replies tonight: {night_ai}")
print("THE WHOLE SHOW, since step 1:")
print(f"  jobs done: {q(done)}   failed and tried again: {q(retried)}")
print(f"  AI replies kept: {kept} -- demo price 1 cent each: ${kept * 0.01:.2f}, not a bill")
if todo:
    print(f"The one thing a person must do today: decide -- {todo[0]}.")
    item, price = c.execute("select item, price from orders where order_no=9").fetchone()
    print(f"Order 9 on file: {item}, ${price}.")
else:
    print("Nothing is waiting for a person.")
PY
