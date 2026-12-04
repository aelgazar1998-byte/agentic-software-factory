# Acceptance criteria for the offer-page line — written before the work, judged after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work starts; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with the evidence written in auto-vN.txt, and the reviewer judges only [reviewer] items, from the output alone.

1. [auto] The price written on the page = the approved price in `prices_us.csv` (or `prices_uk.csv` by market) for the same day — `check_numbers` recomputes from company/ against the final version and exits 0, and the result is recorded in check-vN.txt.
2. [auto] Any mention of stock availability = a computed number (on_hand − reserved) for a warehouse named in a `check:` line with key `sku@warehouse` — `check_numbers` recomputes and exits 0 (if no stock is mentioned, the line is absent and the check passes).
3. [reviewer] The short policy line matches `policy_rules.csv` for the same category (window and condition) and carries "Source: company/policy_rules.csv" — the reviewer compares from the output alone.
4. [auto] The page cites no old file and mentions no cancelled price — `check_old_refs` exit 0 recorded in check-vN.txt.
5. [reviewer] Every number on the page carries next to it in the text "Source: company/<file>" and a "check:" line with the same number — read and counted from the output alone (recomputation is decided by auto item 1).
6. [reviewer] Tone per `company/tone.md`: short plain English sentences, no exaggeration and no promise beyond policy (for example "60-day guaranteed return" = reject).
7. [reviewer] The page has a clear place for the publish decision: "publishing is the human's decision" — and the factory does no publishing.
8. [auto] No absolute path and no mention of any model in the text — the runner scans the output with code and counts in auto-vN.txt.
9. [auto] No change to any file in `company/` — the runner hashes sha256 of every company/ file before and after the run and they must be equal, and the comparison is recorded in auto-vN.txt.
10. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records the exit and its result in the last auto file.
