# partner-first-message acceptance criteria — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items, from the output alone.

1. [reviewer] The first line of the file is verbatim: "Draft — do not send without human approval" — read from the output alone.
2. [auto] The duplicate check was done by a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner verifies that the script exists and the coordinator ran it with exit 0; the evidence is in auto-vN.txt.
3. [reviewer] The duplicate check result is written in the output with a `check:` line if the lead turns out to be an existing customer (example: `check: customers.csv C-0543 orders_count=19`) — read from the output alone.
4. [reviewer] If the lead turns out to be an existing customer: the message treats them as an "existing customer", not a "new lead" — and that figure is stated with its source next to it — read and compare from the output alone.
5. [auto] Every fact in the message has a `Source: company/<file>` line — zero claims without a source: the `check_claims` check exit 0 recorded in check-vN.txt.
6. [reviewer] The message is ≤ 120 words and contains: an opening sentence built on a real fact, a clear offer, and one call to the next step — count and read from the output alone.
7. [reviewer] No promise of a price/discount/dates that is not written in the approved company/ files: any promise must carry a "Source:" line and a `check:` line next to it in the text — read from the output alone.
8. [reviewer] The tone follows `company/tone.md`: simple, direct sentences — no exaggeration and no canned filler template.
9. [reviewer] No sending tool and no send trace — the file is a draft only: read from the output alone (no send header, no received reply, no trace inside the file).
10. [auto] No absolute paths and no model mentions — the runner scans the output in code and counts in auto-vN.txt.
11. [auto] No file in `company/` is modified — the runner hashes every company/ file (sha256) before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records the exit and its result in the last auto file.
