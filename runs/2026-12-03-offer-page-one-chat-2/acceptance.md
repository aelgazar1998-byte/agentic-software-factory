# offer-page line acceptance criteria — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts — a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` for the market) for the same day — `check_numbers` recomputes from company/ on the final version and exits 0, with the result recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with the key `sku@warehouse` — `check_numbers` recomputes and exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (the window and the condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries a "Source: company/<file>" line and a "check:" line with the same number next to it in the text — read and counted from the output alone (the recompute is settled by auto item 1).
6. [reviewer] the tone follows `company/tone.md`: short, plain English sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publish decision: "publishing is the human's decision" — and the factory never publishes.
8. [auto] no absolute path and no model name in the text — the runner scans the output in code and counts it in auto-vN.txt.
9. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
