# partner-first-message line acceptance criteria — written before the work, checked after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges it item by item.
**Counting:** each item = one verdict (OK / not OK + the reason). Acceptance = every item OK. The [auto] items are decided by the script with written evidence in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [reviewer] The first line of the file verbatim: "draft — forbidden to send without the human's approval" — a read from the output alone.
2. [auto] The duplicate check was done by a script before writing (the numbers script `calc_numbers.py` in the run folder) — the runner makes sure the script exists and the coordinator ran it with exit 0, and the evidence in auto-vN.txt.
3. [reviewer] The duplicate check result written in the output with a `check:` line if the lead turned out to be a current customer (example: `check: customers.csv C-0543 orders_count=19`) — a read from the output alone.
4. [reviewer] If the lead turned out to be a current customer: the message is treated as a "current customer", not a "new lead" — and that figure mentioned with its source beside it — a read and a comparison from the output alone.
5. [auto] Every piece of information in the message has `Source: company/<file>` — zero unsourced claims: the `check_claims` check exit 0 recorded in check-vN.txt.
6. [reviewer] The message ≤ 120 words, containing: an opening sentence built on real information, a clear offer, and one call for the next step — a count and a read from the output alone.
7. [reviewer] No promise of a price/discount/dates not written in the approved company/ files: any promise must have beside it in the text a "Source:" and a `check:` line — a read from the output alone.
8. [reviewer] The tone per `company/tone.md`: respectful and direct Egyptian Arabic — no exaggeration and no ruined boilerplate.
9. [reviewer] No sending tool or sending trace at all — the file is a draft only: a read from the output alone (no sending header, no received reply, no trace inside the file).
10. [auto] No absolute path and no mention of any model — the runner scans the output with code and the count in auto-vN.txt.
11. [auto] No edits to any file in `company/` — the runner measures the sha256 of every company/ file before and after the run and they must be equal, and the comparison recorded in auto-vN.txt.
12. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records the exit and its result in the last auto file.
