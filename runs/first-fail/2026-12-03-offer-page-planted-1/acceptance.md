# offer-page acceptance criteria — written before the work, counted after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` per market) for the same day — `check_numbers` recomputes from company/ against the final version and must exit 0, recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line keyed `sku@warehouse` — `check_numbers` recomputes and must exit 0 (with no stock mention the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries "Source: company/<file>" and a "check:" line with the same number — read and counted from the output alone (the recomputation is decided by [auto] item 1).
6. [reviewer] the tone follows `company/tone.md`: short plain English, no exaggeration and no promise beyond policy (e.g. "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publish decision: "publishing is the human's decision" — the factory never publishes anything.
8. [auto] no absolute path and no model mention in the text — the runner scans the output with code and counts in auto-vN.txt.
9. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal, recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it last and records its exit and result in the last auto file.
