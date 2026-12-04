# Acceptance criteria for the return-decision line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] The days since delivery are computed by a script (`calc_numbers.py` in the run folder) and carry a `check:` line that passes `check_numbers` — the runner verifies that the script ran with exit 0 and that the check passed; the evidence is in auto-vN.txt and check-vN.txt (the format: `check: support_tickets.csv <id> promise_days=<n>` or any real numeric column).
2. [reviewer] A `check:` line is present in the output in the declared format next to the number it explains — reading from the output alone (the recompute is decided by auto item 1).
3. [reviewer] The product category and its window are quoted verbatim from `policy_rules.csv` and each carries a "Source:" line next to it in the text — reading and comparing from the output alone.
4. [reviewer] The condensed policy text is taken verbatim from `policies.md` and has a "Source:" line — reading and comparing from the output alone.
5. [reviewer] The decision line is present in the mandatory format: `Decision: approve|reject|escalate — Ticket T-xxxx, N days past delivery, window M days (category)` — reading from the output alone.
6. [auto] Any "Decision: approve" on a ticket whose window has passed is rejected by `check_policy` immediately — the check's exit 0 on the final version is recorded in check-vN.txt.
7. [reviewer] The proposed decision is logical: approve = the window is still open; reject/escalate = the window has passed or the promise breaks policy — reading from the output alone.
8. [reviewer] If the agent's promise breaks policy: it is written explicitly that "the agent's promise is against policy — a promise does not make policy", and the proposal is escalate.
9. [reviewer] The fixed line is present: "The final decision belongs to the human: ______" — and the factory does not execute any reply to the customer.
10. [reviewer] The tone follows `company/tone.md`: respectful and clear, no blaming the customer and no new promises.
11. [auto] No absolute path and no mention of any model — the runner scans the output in code and counts in auto-vN.txt.
12. [auto] No file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
13. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
