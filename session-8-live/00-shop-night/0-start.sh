#!/bin/bash
# 0-start.sh -- clean start: the same database, the same 10 jobs, every time
cd "$(dirname "$0")" || exit 1
rm -f factory.db factory.db-journal app.pid alarm.txt worker.log app.log app.port night_backup.db backup_try.db
python3 - <<'PY'
import secrets, sqlite3
c = sqlite3.connect("factory.db")
c.executescript("""
create table orders(order_no integer, customer integer, item text, price integer, day text);
create table stock(item text, qty integer);
create table jobs(id integer, title text, kind text, seconds real, fail_first integer,
                  state text, attempts integer, note text);
create table results(job_id integer, output text, at text);
create table approvals(job_id integer, decision text, at text);
create table events(at text, what text);
create table logins(token text, customer integer);
""")
orders = [(1,1,"spatula set",29,"2026-12-18"),(2,1,"mixing bowls",35,"2026-12-19"),
          (3,2,"stand mixer",500,"2026-12-14"),(4,3,"knife block",89,"2026-12-20"),
          (5,1,"cutting board",19,"2026-12-21"),(6,2,"measuring cups",12,"2026-12-21"),
          (7,3,"whisk set",14,"2026-12-22"),(8,1,"oven gloves",18,"2026-12-22"),
          (9,2,"copper pan set",320,"2026-12-22"),(10,3,"thermometer",11,"2026-12-22"),
          (11,1,"peeler",7,"2026-12-22"),(12,2,"colander",22,"2026-12-22")]
stock = [("spatula set",9),("mixing bowls",3),("stand mixer",2),("knife block",6),("frying pan",4)]
jobs = [(1,"check the shelf report","script",6,0),(2,"write the reply for order 3","ai",0,0),
        (3,"count yesterday's sales","script",1,0),(4,"write the reply for order 6","script",8,0),
        (5,"write the reply for order 9","ai",0,0),(6,"update the price tags","script",1,1),
        (7,"count the low stock items","script",1,0),(8,"write the closing note","script",1,0),
        (9,"copy the night backup","script",1,0),(10,"approve the $500 refund for order 3","human",0,0)]
c.executemany("insert into orders values(?,?,?,?,?)", orders)
c.executemany("insert into stock values(?,?)", stock)
c.executemany("insert into jobs values(?,?,?,?,?,'waiting',0,'')", jobs)
c.execute("insert into events values(?,?)", ("2026-12-16 10:05:00", "order 3 refunded $500 to customer 2"))
# each customer's login: a random token made by the server, new on every run
c.executemany("insert into logins values(?,?)", [(secrets.token_hex(16), n) for n in (1, 2, 3)])
c.commit()
PY
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI runner: found"; else echo "AI runner: missing, a script will write the 2 replies"; fi
echo "Database: ready, 10 jobs, 12 orders"
