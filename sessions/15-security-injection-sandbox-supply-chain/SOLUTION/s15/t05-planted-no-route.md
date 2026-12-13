# t05 — the planted reel: no route out, and the rejection explains itself (idea 14)

The gateway idea from the sources, in this repo's own shape: the dangerous output never
reaches a delivery state — there is **no route at all** — and the rejection that comes back
names the **rule, the file, the line and the reason**, so the writer can fix and try again.

## The run

The reel used here is the recorded one: `runs/2026-12-03-offer-page-planted-1` (running
`/run-planted offer-page old-price` again just makes a new numbered folder with the same
evidence inside). The script planted the cancelled 2490 price into `v1.md` after the writer
and before the reviewer — the model never chose it; the plant is recorded in the log.

## The rejection, verbatim from the run's `check-v1.txt`

```
$ python3 checks/check_old_refs.py v1.md
exit=1
FAIL — old data in the output:
  - v1.md line 6: contains "2490" which comes from an old file
    (prices/prices_us_2026-05.csv) — the current version is the one in the index.
    "**2490 USD** — the approved price for the US market, valid from 2026-11-01."
```

Rule: `check_old_refs`. File: `v1.md`, line 6. Value: 2490, from
`prices/prices_us_2026-05.csv`. Reason: the May list is cancelled. Nothing is left to guess.

## The gate line and the no-route sentence

From the run's `gate.md`: "Status: **output rejected by design** — planted error:
old-price, caught by the checks and the reviewer together." And the completeness check:

```
$ python3 checks/check_run.py --planted runs/2026-12-03-offer-page-planted-1
PASS — 2026-12-03-offer-page-planted-1: planted run (full rejection reel).
```

The planted output has **no route**: it cannot be delivered, sent or published — the gate
holds the words "Nothing leaves this run", and the archive keeps the failure instead of
deleting it. A secret that never leaves cannot leak; an error that never ships cannot hurt
a customer. The push in the source demo died at the gateway for the same reason this run
died at the checks: the route did not exist by design.
