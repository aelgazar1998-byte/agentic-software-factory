# Mission 8 — supervised, then sampling, then exceptions — and what operations watches

## Reviewed per stage (data/s08_outputs.csv — PRACTICE DATA, computed with a script)

| stage | reviewed | out of |
|---|---|---|
| supervised | **10 of 10** | 10 |
| sampling | **5 of 20** | 20 |
| exceptions | **1 of 10** | 10 |
| **total** | **16 of 40** | 40 |

## The wrong outputs and who found each

3 wrong outputs in the batch of 40:

- **o07** (supervised) — found by the **human** (it was reviewed).
- **o16** (sampling) — found by the **check** while the human was not looking at it (unreviewed).
- **o33** (exceptions) — found by the **human** (the flagged exception).

So: **2 by the human, 1 by the check** — in the sampling stage the safety net is both layers together, which is why the unreviewed wrong output still got caught.

## What the human still owns in the exceptions stage

Besides the exceptions themselves, the human keeps owning the **datasets** and the definition of **good enough** quality — that stewardship is what makes the shrinking review load safe instead of lucky.

## What operations watches (RESULTS.md)

The two measures recorded per run: **rounds** and **seconds per role** (analyst · writer · reviewer). The planted runs' reviewer seconds are 70.7, 64.5, 40.9 and 134.5 — **median 67.6 seconds** to reject a planted error. And the file's own warning, copied: "Three runs before and three runs after — that is a very small sample, **not statistical proof**, and no decision should rest on it."
