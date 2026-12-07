# t07 — watch a rejection (the offer-page line with the old-price trap)

The run used: `runs/2026-12-03-offer-page-planted-1` (created by `/run-planted offer-page
old-price`; the runner plants the error after the writer and before the reviewer, and fixing
the output in this run is forbidden by design).

Who rejected it: both layers did. The scripted check rejected it first — `check_old_refs.py`
exited 1 in `check-v1.txt` (exit=1) — and then the independent reviewer, who did not write the
output, also ended `review-v1.md` with FAIL.

The rejection reason, copied verbatim from `check-v1.txt` inside that folder (not from memory):

```
FAIL — old data in the output:
  - v1.md line 6: it contains "2490" which comes from an old file (prices/prices_us_2026-05.csv) — the current version is the one in the index. "**2490 USD** — the approved price for the US market, valid from 2026-11-01."
```

The gate recorded it (`gate.md` in the same folder):

```

Status: **output rejected by design** — planted error: old-price, caught by the checks and the reviewer together.
This is a rejection reel — fixing the output in this run is forbidden.
```

And the reviewer's last lines (`review-v1.md`):

```
Note: item 5 alone blocked approval — a visible number contradiction inside the output itself between the price in the text and its check line.

FAIL
```

Why the executor must not judge its own work: the writer happily sold the old 2,490 price as
"the approved price" — an executor sees what it wants to see, and the meaning of "done",
written wrong, can be gamed; only a rule that recomputes from the index and a reviewer who
did not write the file catch it.
