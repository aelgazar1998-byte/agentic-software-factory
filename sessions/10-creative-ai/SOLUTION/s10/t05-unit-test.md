# t05 — the benchmark is the unit test of a line (idea 8)

The run used: `runs/2026-12-03-offer-page-planted-1` — a recorded planted run of this
repo (created when the exercise itself was built; the folder is a frozen archive and was
not modified). Running `/run-planted offer-page old-price` makes a fresh
`runs/<date>-offer-page-planted` folder with the same files and the same verdict.

The failing check, copied verbatim from `check-v1.txt` in the run folder:

```
$ python3 checks/check_old_refs.py v1.md
exit=1
FAIL — old data in the output:
  - v1.md line 6: it contains "2490" which comes from an old file (prices/prices_us_2026-05.csv)
    — the current version is the one in the index.
```

The planted number is 2490, traced to the cancelled May price list
`prices/prices_us_2026-05.csv`; the current approved price is 2990. The reviewer blocked
approval on the same contradiction (its item 5: the price in the text and the price in
the check line are not the same number), and `gate.md` says "output rejected by design".

**What this run proves and what it does not:** the benchmark lives here as a check
script — `checks/check_old_refs.py` is the unit test of the offer-page line, and it
fails the whole line on the old-price error class every single time, exactly the way
Google Photos described their benchmark as the unit test of the model. A green result on
one planted error class is not a reliability number for the page: "it worked once" is
not 80% — proving the rest is actually good stays with the reviewer and the human gate.
