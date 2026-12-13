# t06 — the jury and the librarian

Two trust patterns from the study layer, both already built in this repo.

## The jury — the independent reviewer

From `factory/agents/reviewer.md`, quoted:

- What it gets: "the path of the final output + the path of the run's `acceptance.md`" — and
  "Read the output file whose path the task gives you — **only those two files**."
- Its Bash rule: "Bash is allowed **for inspection only**: `grep`, word counts,
  `python3 checks/check_*.py <file>`. Editing any file is forbidden."
- Its verdict: a table — `| Item | Verdict | Reason (one line) |` — one row per acceptance item,
  and the last line of the file is `PASS` or `FAIL`. "You must not rewrite the output or say
  'this is better'. Your verdict: ok or not ok + the reason. Fixing is the writer's job."

So the verdict is an opinion backed by itemized evidence — not a fact, and not a rewrite. That
is the jury pattern: independent analysts look at the evidence themselves and return
evidence-cited opinions, which the gate treats as input, with the human holding the last word.

## The librarian — the company door

The door holds the data dictionary and the known weirdness, and it answers "says who" before
any work starts. Running the door on the cancelled price list:

```
python3 -c "import sys; sys.path.insert(0,'mcp'); import company_door as d; print(d.tool_get_file({'path':'prices/prices_us_2026-05.csv'}))"
```

Verbatim refusal:

```
🚫 refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01), reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990. — look for the current version instead (search or list_files).
```

The stale-data count (`company/index.json`):

```
3 old files:
  pages/offer-fryer-2026-10.md
  prices/prices_us_2026-05.csv
  support/claim-cl-0914.md
```

## The two sentences

With the brief attached, the juror stops being independent: it sees what the writer wanted to
see and starts grading the intention instead of the output — the whole point of "only those
two files" is that the judgment must be on what an outside reader holds.

Without the door, every agent guesses its own data dictionary — prices come from whichever
file it happened to open, an old one included — and the confident wrong answer wins, exactly
the failure the librarian exists to prevent: one shared reference, one set of known
weirdness, checked before the work starts.
