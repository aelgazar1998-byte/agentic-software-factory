# offer-page line acceptance criteria — written before the work, checked after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Acceptance = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] the price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ on the final version and must exit 0, with the output recorded in check-vN.txt.
2. [auto] any mention of stock availability = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and must exit 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] the short policy line matches `policy_rules.csv` for the same category (the window and the condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] the page cites no old file and mentions no cancelled price — a `check_old_refs` check with exit 0 recorded in check-vN.txt.
5. [reviewer] every number on the page carries next to it in the text "Source: company/<file>" and a "check:" line with the same number — and "every number" includes title numbers, the product line, and any written date, with no exception; a number with no source and no check line is removed from the page, not left in — read and judged from the output alone (the recompute is decided by auto item 1).
6. [reviewer] tone per `company/tone.md`: short, plain English, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] the page has a clear spot for the publishing decision: "publishing is the human's decision" — and the factory performs no publishing.
8. [auto] no absolute path and no mention of any model in the text — the runner scans the output with code and counts it in auto-vN.txt.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
