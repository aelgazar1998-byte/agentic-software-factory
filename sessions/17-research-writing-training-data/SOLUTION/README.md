# SOLUTION — the saved exercise solution for session 17

Every deliverable in `s17/` was produced by really running the commands on this repo — nothing
typed from memory. Score them all at once:

```
python3 sessions/17-research-writing-training-data/check_s17.py sessions/17-research-writing-training-data/SOLUTION/s17
```

## How each mission was solved (the exact commands and what they printed)

- **t01 — the confident wrong revenue.** A small join script over `company/orders.csv` and
  `company/customers.csv` (markets from the customer's country): true US October revenue
  25,841,020 (2,816 orders), true UK 206,300 (191 orders), while `finance/month_close.csv`
  writes 26,047,320 in the US column — a gap of 206,300. The receipt lines follow the factory
  format (`check: finance/month_close.csv 2026-10 revenue_us_usd=25841020`), and
  `python3 checks/check_numbers.py --company` exits 1 printing "written as 26047320 but should
  be 25841020".
- **t04 — the receipt check.** Row counts of the four cited files (401 / 6000 / 1800 / 120 —
  all README claims supported; the "employees" live in staff.csv) versus the fixture claim in
  `tests/fixtures/bad_report.md`, whose citation is a real but cancelled price list:
  `python3 checks/check_old_refs.py tests/fixtures/bad_report.md` exits 1 ("cites an old file
  ... the approved price is now 2990"). A citation says where a claim came from — not that the
  source says it.
- **t06 — the jury and the librarian.** Quotes lifted verbatim from
  `factory/agents/reviewer.md` (only those two files; Bash inspection only; table + PASS/FAIL),
  the door refusal captured by calling `company_door.tool_get_file` on the cancelled price
  list ("marked status=old ... cancelled price list"), and a script over `company/index.json`
  printing the 3 old files.
- **t08 — slop.** `python3 checks/check_claims.py .../data/claims-draft.md` exits 1
  ("claim without a source — The Atlas Home fryer is the cheapest in the market at 2490 USD.");
  the fixed draft (2990 + `Source: company/prices_us.csv`) prints "PASS — every claim has a
  source from company/."; the marker list in check_claims.py explains the silence on
  "Guaranteed" (capital G vs the lowercase rule); slop-sample.md holds 4 em dashes and deleting
  all of them changes 0 claims.
- **t11 — the repo's synthetic pipeline.** `python3 -c "import json;a=json.load(open('answers.json'))..."`
  prints the 7 planted problems and the generated_by line ("recomputed ... never hand-written");
  the six components mapped to make_company.py / checks / reviewer.md / the `attempts` field in
  `runs/2026-12-03-weekly-report-1/log.jsonl`.
- **t13 — run the collapse.** `python3 sessions/17-research-writing-training-data/tools/collapse_sim.py`
  run twice (identical output — seeded): purple vanished at generation 1, yellow at 4, green at
  10, blue at 17, baseline ends with 1 color (red 20); anchor 2/20 real marbles and accumulate
  keep 5 colors (rarest survivor: 7 marbles).
- **t15 — the adapter math.** Quotes from `factory/ROLES.md` ("no model in this repo is
  fine-tuned."; the 500+ checked examples threshold) plus the python one-liner from the
  exercise: 1024 x 3584 = 3670016 weights; rank 16 adapter = 73728 trainable (2.01 percent) =
  147456 bytes; 752M weights: 1504 MB at 16-bit vs 376 MB at 4-bit.

## Notes

- The practice files under `data/` and the jar simulator under `tools/` are invented for
  training and marked as such; every other number comes from the repo's own files.
- No line of the factory was modified to build this session: everything lives under
  `sessions/17-research-writing-training-data/`.
