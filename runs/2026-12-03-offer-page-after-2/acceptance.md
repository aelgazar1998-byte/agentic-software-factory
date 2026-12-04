# acceptance criteria for the offer-page line — written before the work, checked after it

every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
the coordinator hands this file to the writer before starting; a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and exits 0, and the result is recorded in check-vN.txt.
2. [auto] any stock-availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with a `sku@warehouse` key — `check_numbers` recomputes and exits 0 (no warehouse mention = no line and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries in the text a "Source: company/<file>" line and a "check:" line with the same number — "every number" includes the title numbers, the product line and any written date, no exceptions; a number without both is removed from the page, not left in — read and judge from the output alone (the recompute is settled by auto item 1).
6. [reviewer] tone follows `company/tone.md`: short plain sentences, no exaggeration and no promise beyond policy (e.g. "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear place for the publish decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] no absolute path and no model mention in the text — the runner scans the output by code and counts it in auto-vN.txt.
9. [auto] no modification of any file in `company/` — the runner measures sha256 of every company/ file before and after the run and they must be equal, and the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
