# offer-page line acceptance criteria — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items from the output alone.

1. [auto] The price on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` for the market) for the same day — `check_numbers` recomputes from company/ on the final version and exits 0, and the result is recorded in check-vN.txt.
2. [auto] Any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named by a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and exits 0 (if stock is not mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] Every number on the page carries "Source: company/<file>" and a "check:" line with the same number — read and counted from the output alone (the recompute is decided by auto item 1).
6. [reviewer] Tone per `company/tone.md`: short plain sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — and the factory does no publishing.
8. [auto] No absolute path and no model mention in the text — the runner scans the output in code and counts in auto-vN.txt.
9. [auto] No modification to any file in `company/` — the runner measures sha256 of every company/ file before and after the run and they must match, with the comparison recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
