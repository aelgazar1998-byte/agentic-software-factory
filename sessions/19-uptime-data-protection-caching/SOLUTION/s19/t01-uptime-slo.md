# t01 — uptime says nothing

## The counts (every folder under runs/, checked with the repo's own check)

```
run folders found: 26     |  all 26 open and hold files — an uptime report would say 100% up
pass (exit 0): 18
fail (exit=1): 8
  runs/2026-12-03-offer-page-planted-1
  runs/2026-12-03-partner-first-message-planted-1
  runs/2026-12-03-return-decision-planted-1
  runs/2026-12-03-weekly-report-planted-1
  runs/archive-old-company
  runs/archive-partial
  runs/archive-scripted
  runs/first-fail
```

## The verbatim FAIL lines (copied from the run folder, not from memory)

`python3 checks/check_run.py runs/2026-12-03-offer-page-planted-1` prints, exit=1:

```
FAIL — the run is incomplete or the output is rejected:
```

and inside, from the same folder's `check-v1.txt`:

```
FAIL — old data in the output:
  - v1.md line 6: it contains "2490" which comes from an old file (prices/prices_us_2026-05.csv) — the current version is the one in the index.
```

## The two sentences

An uptime dashboard looking at these 26 folders would show 100% — every folder exists, opens, and holds files — while 8 of the 26 are not correct and must never ship. Uptime only measures "it answers requests"; the SLO has to measure "it answers right", which here is what `checks/check_run.py`, the independent reviewer and the human gate do — that is the error budget spent on catching wrong answers before they leave, not after.
