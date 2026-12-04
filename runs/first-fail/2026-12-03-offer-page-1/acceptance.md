# offer-page line acceptance criteria — written before the work, counted after the work

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script, with evidence written in auto-vN.txt; the reviewer judges only [reviewer] items, from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` per market) for the same day — `check_numbers` recomputes it from company/ on the final version and it exits 0, with the result recorded in check-vN.txt.
2. [auto] Any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named by a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — the `check_old_refs` check exits 0, recorded in check-vN.txt.
5. [reviewer] Every number on the page carries "Source: company/<file>" in the text and a "check:" line with the same number — read and counted from the output alone (the recompute is decided by auto item 1).
6. [reviewer] Tone follows `company/tone.md`: short, simple, direct sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — the factory performs no publishing.
8. [auto] No absolute path and no model mention in the text — the runner scans the output in code and counts in auto-vN.txt.
9. [auto] No file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal, with the comparison recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
