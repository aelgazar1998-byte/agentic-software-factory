# Lab 2 - the ACCEPT check

Goal: never trust "done" - one command proves the work, before and after.

Commands (default worker is claude -p --permission-mode acceptEdits, brief on stdin):
  python3 run.py brief_good.txt --with 'python3 worker_offline.py'
  python3 run.py brief_good.txt --with 'true'
  python3 run.py brief_bad.txt --with 'true'
  python3 run.py brief_empty.txt --with 'true'

What you should see (from a real run of the first command):

  clean: nothing to remove
  before: rc=1
  worker> offline worker: no model here, plain code only
  worker: rc=0
  after: rc=0
  ledger: row 1 in ledger.csv
  DONE

The check failed before (no page), the worker built it, the same check passed after.
A brief with no ACCEPT line, prose like "looks good", or a missing RESULT is REJECTED for 0 tokens.
brief_empty.txt --with 'true' ends before the worker runs: its ACCEPT (true) already
passes, so run.py prints "passes before any work" and exits 2 -- a fake check proves nothing.

One thing to change: in brief_good.txt make the check also want "$29", run the
first command again, and watch it end with after: rc=1 / FAILED.
