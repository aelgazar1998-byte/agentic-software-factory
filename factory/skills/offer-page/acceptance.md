# Acceptance criteria for the offer-page line — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before starting, a copy stays in the run folder, and the reviewer judges item by item.
**The count:** each item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and exited 0, and the result is recorded in check-vN.txt.
2. [auto] Any mention of stock availability = a computed number (on_hand − reserved) for a warehouse named with a `check:` line keyed `sku@warehouse` — `check_numbers` recomputes and exited 0 (if there is no stock mention, the line is absent and the check passes).
3. [reviewer] The shortened policy line matches `policy_rules.csv` for the same category (the window and the condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — the `check_old_refs` check exited 0, recorded in check-vN.txt.
5. [reviewer] Every number on the page carries in the text a "Source: company/<file>" line and a "check:" line with the same number — and "every number" includes headline numbers, the product line, and any written date, with no exceptions; a number without a source and a check line is removed from the page, not left there — read and counted from the output alone (the recomputation is decided in auto item 1).
6. [reviewer] The tone follows `company/tone.md`: short direct sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — and the factory does not publish anything.
8. [auto] No absolute path and no mention of any model in the text — the runner scans the output by code and the count is in auto-vN.txt.
9. [auto] No file in `company/` was modified — the runner measures sha256 of every company/ file before and after the run and they must be equal, with the comparison recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records the exit and result in the last auto file.
