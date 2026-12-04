# Acceptance criteria for the weekly-report line — written before the work, counted after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only [reviewer] items, from the output alone.

1. [auto] the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records each check's output and exit code in check-vN.txt; any failure = the round is not accepted.
2. [auto] every number comes from `numbers.md`, produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies both files exist and the coordinator ran the script (exit 0 recorded in the log), evidence in auto-vN.txt.
3. [reviewer] zero numbers from the head: every number in the report matches the value quoted next to it in the text (a "Number:" line and a "check:" line) — the reviewer compares each number against its line from the output alone and rejects any massaged number.
4. [reviewer] every number in the report carries "Source: company/<file>" and a "check:" line written next to it in the text — read and counted from the output alone (the recompute is settled by auto item 1).
5. [auto] markets are separated: the US market on its own line/column and the UK market on its own line/column — **no number sums two markets**. The runner scans the output line by line and rejects any line carrying one number next to one market label and another number next to the other (example: "N US market and M UK market" on one line), counted in auto-vN.txt.
6. [reviewer] the report contains verbatim: the revenue for the stated period, the expenses, the difference, and at most one alert if a cell does not respect its rule (the computed value is adopted and the difference stated) — the warning about the cell lives in numbers.md only; fixing company/ files is forbidden and the report states the difference instead.
7. [reviewer] the period is written verbatim in every section (the month/week exactly as it is in the CSV).
8. [reviewer] tone per `company/tone.md`: an internal report — the truth as it is, no beautifying numbers.
9. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] no absolute path and no model mention — the runner scans the output with code and counts in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` at the end = PASS — the runner runs it last and records the exit code and result in the last auto file.
