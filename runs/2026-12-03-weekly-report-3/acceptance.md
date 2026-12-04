# Acceptance criteria for the weekly-report production line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script, with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] The four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records the output and exit of each check in check-vN.txt; any failure = the round is not accepted.
2. [auto] Every number coming from `numbers.md` was produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies that both files exist and that the coordinator ran the script (exit 0 recorded in the log); the evidence is in auto-vN.txt.
3. [reviewer] Zero numbers from the head: every number in the report matches the stated value next to it in the text (a "Number:" line and a "check:" line) — the reviewer compares each number to its line from the output alone and rejects any massaged number.
4. [reviewer] Every number in the report carries a "Source: company/<file>" line and a "check:" line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] Markets separated: the US column on its own line/column and the UK column on its own line/column — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a number next to one market label and a number next to the other market label (example: "N USD and M USD" on one line), and the count lands in auto-vN.txt.
6. [reviewer] The report contains verbatim: revenue for the stated period, expenses, the difference, and at most one alert if a cell does not respect its rule (the computed value is adopted and the difference stated) — the warning on the cell lives in numbers.md only; fixing company/ files is forbidden and must not appear in the report.
7. [reviewer] The period is written verbatim in every section (the month/week exactly as in the CSV).
8. [reviewer] Tone per `company/tone.md`: an internal report — the facts as they are, no polishing of numbers.
9. [auto] No modification of any file in `company/` — the runner hashes every company/ file with sha256 before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] No absolute path and no mention of any model — the runner scans the output with code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records the exit and result in the last auto file.
