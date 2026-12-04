# Acceptance criteria for the return-decision line — written before the work, counted after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only [reviewer] items, from the output alone.

1. [auto] the days elapsed since delivery are computed by a script (`calc_numbers.py` in the run folder) and carry a `check:` line that passes `check_numbers` — the runner verifies the script ran with exit 0 and the check passed, evidence in auto-vN.txt and check-vN.txt (format: `check: support_tickets.csv <number> promise_days=<n>` or any real numeric column).
2. [reviewer] a `check:` line is present in the output in the declared format, next to the number it explains — read from the output alone (the recompute is settled by auto item 1).
3. [reviewer] the product category and its window are quoted verbatim from `policy_rules.csv` and carry "Source:" next to them in the text — read and compared from the output alone.
4. [reviewer] the condensed policy text is taken verbatim from `policies.md` and carries "Source:" — read and compared from the output alone.
5. [reviewer] the decision line is present in the mandatory format: `Decision: approve|reject|escalate — ticket T-xxxx, N days have passed since delivery, the window is M days (category)` — read from the output alone.
6. [auto] any "Decision: approve" on a ticket whose window has expired is rejected by `check_policy` immediately — the check's exit 0 on the final version is recorded in check-vN.txt.
7. [reviewer] the proposed decision is logical: approve = the window is still open; reject/escalate = the window has passed or the promise breaks policy — read from the output alone.
8. [reviewer] if the agent's promise breaks policy: the text states it explicitly — "the agent's promise breaks policy — a promise does not make policy" — and the proposal is escalate.
9. [reviewer] the fixed line is present: "The final decision is the human's: ______" — and the factory executes no reply to the customer.
10. [reviewer] tone per `company/tone.md`: respectful and clear — no blaming the customer and no new promises.
11. [auto] no absolute path and no model mention — the runner scans the output with code and counts in auto-vN.txt.
12. [auto] no file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
13. [auto] `python3 checks/check_run.py <run-folder>` at the end = PASS — the runner runs it last and records the exit code and result in the last auto file.
