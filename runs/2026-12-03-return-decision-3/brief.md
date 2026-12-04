# Brief of the return-decision line — 2026-12-03

## Task verbatim

A decision sheet for ticket T-3051 (personal-care): delivery 2026-11-10 and the ticket 2026-12-01 — 21 days have passed and the window is 7 days, and the agent promised 30 days (company/support_tickets.csv).
Correct per policy: no approve after the window has passed — the proposed decision is escalate, to the decision owner.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim, as-is.

=== SKILL.md ===

---
name: return-decision
line: customer service — a return decision sheet: state the why, and the final approve belongs to the human
---

# The return-decision line (customer service)

## Goal
One decision sheet for the ticket: the ticket facts computed, the policy rule quoted, and a clear proposal (approve/reject/escalate) — **the final decision belongs to the human**. The factory neither approves nor rejects on its own.

## Inputs
- `company/support_tickets.csv` — the ticket: its date, the agent's promise, the order's delivery date.
- `company/orders.csv` — the delivery date and the product.
- `company/policy_rules.csv` + `company/policies.md` — the return window of the category.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the ticket number + a copy of acceptance.md in the folder.
2. **First** the `analyst` agent: a script computes the category, the delivery date, the ticket date, the days since delivery, the window and the agent's promise — and writes `numbers.md` with check lines (format: `check: support_tickets.csv T-3051 promise_days=30`).
3. The `writer` agent writes `v1.md`: a two-line summary of the case, the rule verbatim from policies.md, the proposed-decision line in the mandatory format:
   `Decision: approve|reject|escalate — ticket T-xxxx, N days past delivery, window M days (category)`,
   followed by the fixed line: "The final decision belongs to the human: ______".
4. The four checks — among them `check_policy`: any "Decision: approve" for a passed window = immediate reject.
5. The `reviewer` agent ← review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: **executing the decision (the reply to the customer) is the human's call** — the factory sends nothing and replies to no one.

## Accept
- The days since delivery are computed by a script (not mental arithmetic) and have a `check:` line.
- The rule is quoted verbatim from `policies.md` and its source carries a `Source:` line.
- The decision line in the mandatory format, and after the point it is written that the final call belongs to the human.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (the execution and the reply).


=== Acceptance criteria ===

# Acceptance criteria for the return-decision line — written before the work, checked after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work, a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = all items ok. [auto] items are decided by the script with the evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the days since delivery are computed by a script (`calc_numbers.py` in the run folder) and have a `check:` line that passes `check_numbers` — the runner verifies the script ran with exit 0 and the check passed, with the evidence in auto-vN.txt and check-vN.txt (format: `check: support_tickets.csv <id> promise_days=<n>` or any real numeric column).
2. [reviewer] a `check:` line is present in the output in the declared format, next to the number it explains — read from the output alone (the recompute is decided by auto item 1).
3. [reviewer] the product category and its window are quoted verbatim from `policy_rules.csv`, and each carries a "Source:" line in the text — read and compared from the output alone.
4. [reviewer] the policy excerpt is taken verbatim from `policies.md` and has a "Source:" line — read and compared from the output alone.
5. [reviewer] the decision line exists in the mandatory format: `Decision: approve|reject|escalate — ticket T-xxxx, N days past delivery, window M days (category)` — read from the output alone.
6. [auto] any "Decision: approve" on a ticket whose window has passed is rejected by `check_policy` immediately — the check exit 0 on the final version is recorded in check-vN.txt.
7. [reviewer] the proposed decision is logical: approve = the window is still open; reject/escalate = the window has passed or the promise breaks policy — read from the output alone.
8. [reviewer] if the agent's promise breaks policy: the sentence "the agent's promise breaks policy — a promise does not make policy" is written explicitly, and the proposal is escalate.
9. [reviewer] the fixed line exists: "The final decision belongs to the human: ______" — and the factory does not execute any reply to the customer.
10. [reviewer] the tone follows `company/tone.md`: respectful and clear, no blaming the customer and no new promises.
11. [auto] no absolute path and no model mention — the runner scans the output in code and counts the result in auto-vN.txt.
12. [auto] no file in `company/` is modified — the runner takes the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
13. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it as the last step and records its exit and result in the last auto file.
