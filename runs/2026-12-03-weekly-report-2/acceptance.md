# weekly-report line acceptance criteria — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records the output and the exit of each check in check-vN.txt; any failure = the round is not accepted.
2. [auto] every number comes from `numbers.md`, produced by a script saved in the run folder (`calc_numbers.py`) — the runner confirms both files exist and that the coordinator ran the script (exit 0 recorded in the log), with the evidence in auto-vN.txt.
3. [reviewer] zero numbers from the head: every number in the report matches the value stated next to it in the text (the "Number:" line and the `check:` line) — the reviewer compares each number against its line from the output alone, and rejects any massaged number.
4. [reviewer] every number in the report carries a "Source: company/<file>" line and a `check:` line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] the markets are separated: US in one line/column and UK in another — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a number next to one market and a number next to the other (example: "N USD US" and "M USD UK" on one line), and the count lands in auto-vN.txt.
6. [reviewer] the report contains exactly: revenue for the stated period, the expenses, the difference, and at most one alert if a cell does not follow its rule (the computed value is adopted and the difference explained) — the warning about the cell lives only in numbers.md; fixing company/ files must not appear in the report.
7. [reviewer] the period is written verbatim in every section (the month/week as it is in the CSV).
8. [reviewer] the tone follows `company/tone.md`: an internal report — facts as they are, no dressing up numbers.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal, with the comparison recorded in auto-vN.txt.
10. [auto] no absolute path and no model mention — the runner scans the output with code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
