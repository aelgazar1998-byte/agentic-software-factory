# Session 8 live story: the shop at night

One small shop that sells kitchen tools closes for the night. 10 jobs wait.
A worker (a script, not a model) runs them alone, dies once, is started again,
stops at a job that needs a person, serves the shop web page, survives a bad
release with a rollback, tries a backup, and leaves a morning report.

## How to run

    bash go.sh            # the whole story, one Enter per step
    bash go.sh 5          # start at step 5 (earlier steps run silently first)

Each step starts with a yellow NEXT line and waits for Enter.
Playing it twice gives the same story: 0-start.sh rebuilds the same data
(with new login tokens). The AI replies may be worded differently.

## What you need

    bash doctor.sh

- bash and python3 (standard library only, no packages to install).
- To see the two real AI replies (jobs 2 and 5): Claude Code or the GLM
  launcher on this machine (ai.sh picks what is there). Without an AI runner
  the story still runs: a script writes the replies and the screen says so.

## The steps

1. The jobs wait - the 10 jobs and the queue.
2. The worker dies - stopped for real in the middle of a job.
3. It continues - the half-done job starts again, no job is saved twice.
4. The approval screen - the $500 refund, a person types yes or no.
5. The app is live - /health and order 3 on 127.0.0.1, opened with a login token.
6. Another customer's order - the owner check turns a leak into REFUSED.
   The caller comes from the login token, never from the address.
7. A bad release - app_v2 takes the same port and fails /health. 3 or more
   failed checks out of 10 raise the alarm, with its time.
8. Back to the good one - one Enter runs the rollback script; it shows how long
   the page was broken, your wait included.
9. A backup that was tried - break a copy, restore it from night_backup.db
   (written by job 9), count the orders.
10. The lights go off - new jobs run alone at speed, then the morning report:
    tonight's numbers, then the numbers of the whole show.

The web app is stopped at the end and on Ctrl-C. Counts come from the database
and times from real timers. Orders, amounts and the 1 cent price are demo data.
