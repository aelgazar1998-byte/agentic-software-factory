# weekly-report production line acceptance criteria — written before the work, counted after the work

the coordinator hands this file to the writer before the work, a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok.

1. the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version.
2. every number comes from `numbers.md`, produced by a script saved in the run folder (`calc_numbers.py`) — zero numbers from your head.
3. every number carries a `Source: company/<file>` line and a `check:` line that passes `check_numbers`.
4. markets are separated: the US market in its own line/column and the UK market in its own line/column — **no total mixes markets**.
5. the report contains, verbatim: the revenue for the stated period, the expenses, the difference, and one alert at most if a cell does not respect its rule (the computed value is adopted and the difference is stated).
6. the period is written verbatim in every section (month/week as-is in the CSV).
7. tone per `company/tone.md`: an internal report — the truth as-is, no massaging of numbers.
8. no file in `company/` is ever modified — the warning lives in numbers.md only.
9. no absolute path and no model mention.
10. `python3 checks/check_run.py <run-folder>` as the last move = PASS.
