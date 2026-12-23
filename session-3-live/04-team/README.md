Goal: two workers write one report -- a shared file loses lines, owned files plus handoffs lose none.

Commands:
  python3 team.py --mode shared   # both rewrite out/report.md -> lines lost, exit 1
  python3 team.py --mode owned    # own file + handoff per worker, orchestrator merges -> exit 0

What you should see (from a real run):

  $ python3 team.py --mode shared
  mode shared: 2 workers x 50 lines, one file out/report.md
  worker 1 done
  worker 2 done
  expected 100 lines, found 52
  LOST 48 lines

  $ python3 team.py --mode owned
  mode owned: 2 workers x 50 lines, own file + handoff each
  worker 2 done -> out/worker_2.md
  worker 1 done -> out/worker_1.md
  handoff 1 ok (done 50, left 0)
  handoff 2 ok (done 50, left 0)
  expected 100 lines, found 100
  COMPLETE

The lost count changes every run. prompt.txt is the same rule for a coding agent with 2 subagents. Try: change the first sleep 0.3 in worker_shared to 0 and to 1, and watch the lost count.
