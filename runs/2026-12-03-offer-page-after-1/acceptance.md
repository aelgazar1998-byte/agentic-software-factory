# Acceptance criteria for the offer-page line — written before the work, judged after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before it starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items, from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes it from company/ against the final version and it exits 0, and the result is recorded in check-vN.txt.
2. [auto] Any stock availability mention = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with the key `sku@warehouse` — `check_numbers` recomputes it and it exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — a `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] Every number on the page carries in the text "Source: company/<file>" and a "check:" line with the same number — and "every number" includes the title numbers, the product line and any written date, with no exception; a number with no source and no check line is removed from the page, not left in — read and judged from the output alone (the recompute is settled by auto item 1).
6. [reviewer] The tone follows `company/tone.md`: short, direct English sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publishing decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] No absolute path and no model name in the text — the runner scans the output with code and the count is in auto-vN.txt.
9. [auto] No modification of any file in `company/` — the runner measures the sha256 of every company/ file before and after the run and they must match, and the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
