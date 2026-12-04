# Acceptance criteria for the partner-first-message line — written before the work, counted after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only [reviewer] items, from the output alone.

1. [reviewer] the file's first line is literally: "Draft — do not send it without the human's approval" — read from the output alone.
2. [auto] the duplicate check ran as a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner verifies the script exists and the coordinator ran it with exit 0, evidence in auto-vN.txt.
3. [reviewer] the duplicate-check result is written in the output with a `check:` line if the lead turned out to be an existing customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] if the lead turned out to be an existing customer: the message treats them as an "existing customer", not a "new lead" — and the number is quoted with its source next to it — read and compared from the output alone.
5. [auto] every fact in the message carries `Source: company/<file>` — zero claims without a source: `check_claims` exit 0 recorded in check-vN.txt.
6. [reviewer] the message is ≤ 120 words and contains: an opening line built on a real fact, one clear offer, and a single call to the next step — count and read from the output alone.
7. [reviewer] no promise of a price/discount/timeline that is not written in the approved company/ files: any promise must carry "Source:" and a `check:` line next to it in the text — read from the output alone.
8. [reviewer] tone per `company/tone.md`: respectful, direct English sentences — no exaggeration and no canned boilerplate.
9. [reviewer] no sending tool and no trace of sending — the file is a draft only: read from the output alone (no send header, no received-by reply, no trace inside the file).
10. [auto] no absolute path and no model mention — the runner scans the output with code and counts in auto-vN.txt.
11. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` at the end = PASS — the runner runs it last and records the exit code and result in the last auto file.
