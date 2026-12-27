#!/usr/bin/env python3
# worker.py -- the night worker. A script, not a model: it takes jobs from the database one by one.
import os, re, sqlite3, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "factory.db")
NIGHT = "--night" in sys.argv

def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")

def say(c, what):
    c.execute("insert into events values(?,?)", (now(), what))
    c.commit()

def take(c):
    # a worker that died leaves its job marked running; a fresh worker takes it again
    c.execute("update jobs set state='waiting' where state='running'")
    c.commit()
    j = c.execute("select id, title, kind, seconds, fail_first from jobs"
                  " where state='waiting' order by id limit 1").fetchone()
    if j:
        c.execute("update jobs set state='running' where id=?", (j[0],))
        c.commit()
    return j

def save(c, jid, output):
    c.execute("insert into results values(?,?,?)", (jid, output, now()))
    c.execute("update jobs set state='done', attempts=attempts+1 where id=?", (jid,))
    say(c, f"job {jid} done")

def fail_once(c, jid):
    c.execute("update jobs set state='waiting', attempts=attempts+1 where id=?", (jid,))
    say(c, f"job {jid} failed once, tried again")

def do_work(c, jid, title):
    if jid == 1:
        n = c.execute("select count(*) from orders").fetchone()[0]
        return f"shelf report: {n} orders on file"
    if jid == 3:
        s = c.execute("select sum(price) from orders where day='2026-12-22'").fetchone()[0]
        return f"sales of 2026-12-22: ${s}"
    if jid == 4:
        return "Hello! Your order 6 ships tomorrow. Thank you. (template reply)"
    if jid == 6:
        # a fixed value, not +10: running this job twice gives the same stock
        c.execute("update stock set qty=13 where item='mixing bowls'")
        return "price tags updated"
    if jid == 7:
        n = c.execute("select count(*) from stock where qty<5").fetchone()[0]
        return f"{n} items are low on stock"
    if jid == 8:
        return "closing note: shop closed, lights off, report at sunrise"
    if jid == 9:
        subprocess.run(["cp", DB, os.path.join(HERE, "night_backup.db")], check=True)
        return "backup copied to night_backup.db"
    return f"done: {title}"

def script_job(c, jid, title, seconds, ff):
    if ff and c.execute("select attempts from jobs where id=?", (jid,)).fetchone()[0] == 0:
        time.sleep(seconds * 0.5)
        fail_once(c, jid)
        print(f"job {jid} failed once ({title}), the worker tries it again", flush=True)
        return
    time.sleep(seconds)
    save(c, jid, do_work(c, jid, title))

def ai_job(c, jid, title):
    n = title.split()[-1]
    prompt = (f"Write a short polite reply (max 15 words) telling a customer that order {n}"
              f' ships tomorrow. Use the words "order {n}" and "tomorrow". Reply text only.')
    env = {**os.environ, "AI_SECONDS": "30"}
    r = subprocess.run(["bash", "-c", 'source "$1/ai.sh"; ai "$2"', "bash", HERE, prompt],
                       capture_output=True, text=True, env=env, timeout=120)
    out = (r.stdout or "").strip().splitlines()[-1].strip() if (r.stdout or "").strip() else ""
    # the check: short, names this order, says tomorrow. Anything else is not saved as AI text.
    named = re.search(rf"\border\s*#?{n}\b", out, re.I)
    if len(out) <= 200 and named and re.search(r"\btomorrow\b", out, re.I):
        save(c, jid, f"{out} (written by the real AI)")
        print(f"job {jid}: the real AI wrote the reply", flush=True)
    else:
        save(c, jid, f"Hello! Your order {n} ships tomorrow. Thank you."
             " (no AI reply passed the check, a script replied)")
        print(f"job {jid}: no AI reply passed the check, a script wrote a simple reply", flush=True)

def human_job(c, jid):
    c.execute("update jobs set state='human' where id=?", (jid,))
    say(c, f"job {jid} needs a person")
    print(f"job {jid} needs a person, the worker stops here", flush=True)

def main():
    c = sqlite3.connect(DB, timeout=15)
    low = 0.1 if NIGHT else 1.0
    while True:
        j = take(c)
        if not j:
            print("no more waiting jobs", flush=True)
            break
        jid, title, kind, seconds, ff = j
        print(f"working on job {jid}: {title}", flush=True)
        if kind == "script":
            script_job(c, jid, title, (seconds or 0) * low, ff)
        elif kind == "ai":
            ai_job(c, jid, title)
        else:
            human_job(c, jid)
            break
    c.close()

main()
