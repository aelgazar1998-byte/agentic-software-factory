# Acceptance criteria for the weekly-report line — written before the work, checked after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Count:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with the evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records each check's output and exit in check-vN.txt; any failure = the round is not accepted.
2. [auto] every number comes from `numbers.md` produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies that both files exist and that the coordinator ran the script (exit 0 recorded in the log); the evidence is in auto-vN.txt.
3. [reviewer] zero numbers from the head: every number in the report matches the value declared next to it in the text (a "Number:" line and a `check:` line) — the reviewer compares the number with its line from the output alone and rejects any massaged number.
4. [reviewer] every number in the report carries a "Source: company/<file>" line and a `check:` line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] markets kept apart: the US market in its own line/column and the UK market in its own line/column — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a US-market number and a UK-market number together, and the count lands in auto-vN.txt.
6. [reviewer] the report contains verbatim: the revenue for the stated period, the expenses, the difference, and at most one warning if a cell breaks its rule (the computed value wins and the gap is stated) — the cell warning belongs in numbers.md only; fixing company/ files must never be written in the report.
7. [reviewer] the period is written verbatim in every section (the month/week exactly as in the CSV).
8. [reviewer] the tone follows `company/tone.md`: an internal report — the facts as they are, no massaging of numbers.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] no absolute path and no model name — the runner scans the output in code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
