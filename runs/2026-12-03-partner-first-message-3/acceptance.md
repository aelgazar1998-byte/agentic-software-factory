# Acceptance criteria for the partner-first-message line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [reviewer] the first line of the file, verbatim: "Draft — sending it without human approval is forbidden" — read from the output alone.
2. [auto] the duplicate check ran as a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner verifies the script exists and that the coordinator ran it with exit 0, evidence in auto-vN.txt.
3. [reviewer] the duplicate-check result is written in the output with a `check:` line if the lead turned out to be an existing customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] if the lead turned out to be an existing customer: the message treats them as an "existing customer", not a "new lead" — and the number is stated with its source next to it — read and compare from the output alone.
5. [auto] every fact in the message has a `Source: company/<file>` line — zero claims without a source: the `check_claims` check exits 0, recorded in check-vN.txt.
6. [reviewer] the message is ≤ 120 words and has: an opening line built on a real fact, a clear offer, and one call to action for the next step — count and read from the output alone.
7. [reviewer] no promise of a price/discount/dates that is not written in the approved company/ files: any promise must carry a "Source:" line and a `check:` line next to it in the text — read from the output alone.
8. [reviewer] the tone follows `company/tone.md`: simple, direct, respectful sentences — no exaggeration and no worn-out boilerplate.
9. [reviewer] no sending tool and no send trace — the file is a draft only: read from the output alone (no send header, no received reply, no trace inside the file).
10. [auto] no absolute path and no model mention — the runner scans the output in code and counts in auto-vN.txt.
11. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
