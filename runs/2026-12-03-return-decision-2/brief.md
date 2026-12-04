# return-decision line brief — 2026-12-03

## Task verbatim

A decision sheet for ticket T-3051 (personal-care): delivery 2026-11-10 and the ticket 2026-12-01 — 21 days have passed and the window is 7 days, and the agent promised 30 days (company/support_tickets.csv).
Right per policy: no approval after the window has passed — the proposed decision is escalate to the decision owner.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim.

=== SKILL.md ===

---
name: return-decision
line: customer service — a return decision sheet: state why, and the final approval belongs to the human
---

# The return decision line (customer service)

## Goal
One decision sheet for the ticket: the ticket facts computed, the policy rule quoted, and a clear proposal (approve/reject/escalate) — **the final decision is the human's**. The factory neither approves nor rejects on its own.

## Inputs
- `company/support_tickets.csv` — the ticket: its date, the agent promise, the order delivery date.
- `company/orders.csv` — the delivery date and the product type.
- `company/policy_rules.csv` + `company/policies.md` — the return window for the category.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the ticket number + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script computes the category, the delivery date, the ticket date, the days elapsed, the window, and the agent promise — and writes `numbers.md` with check lines (format: `check: support_tickets.csv T-3051 promise_days=30`).
3. agent `writer` writes `v1.md`: a two-line case summary, the rule verbatim from policies.md, the proposed decision line in the mandatory format:
   `Decision: approve|reject|escalate — Ticket T-xxxx, N days since delivery, window M days (category)`,
   and after it the fixed line: "The final decision is the human's: ______".
4. the four checks — among them `check_policy`: any "Decision: approve" for a passed window = immediate reject.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (3 rounds max).
6. gate.md: **executing the decision (the reply to the customer) is the human's call** — the factory sends nothing and never replies on its own.

## Accept
- the days elapsed are computed by a script (not mental math) and have a `check:` line.
- the rule is quoted verbatim from `policies.md` with a `Source:` line for its origin.
- the decision line in the mandatory format, with it written after the point that the final call is the human's.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (execution and the reply).


=== Acceptance criteria ===

# return-decision line acceptance criteria — written before the work, counted after it

every item has one owner: [auto] the script, [reviewer] the independent reviewer.
the coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt; the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the days elapsed since delivery are computed by a script (`calc_numbers.py` in the run folder) and have a `check:` line that passes `check_numbers` — the runner confirms the script ran with exit 0 and the check passed, with evidence in auto-vN.txt and check-vN.txt (format: `check: support_tickets.csv <ticket> promise_days=<n>` or any real numeric column).
2. [reviewer] a `check:` line is present in the output in the declared format, next to the number it explains — read from the output alone (recompute is decided by auto item 1).
3. [reviewer] the product category and its window are quoted verbatim from `policy_rules.csv` and each carries a "Source:" line beside it — read and compared from the output alone.
4. [reviewer] the short policy text is taken verbatim from `policies.md` and has a "Source:" line — read and compared from the output alone.
5. [reviewer] the decision line is present in the mandatory format: `Decision: approve|reject|escalate — Ticket T-xxxx, N days since delivery, window M days (category)` — read from the output alone.
6. [auto] any "Decision: approve" on a ticket whose window has passed is rejected by `check_policy` immediately — the check exit 0 on the final version is recorded in check-vN.txt.
7. [reviewer] the proposed decision is logical: approve = the window is still open; reject/escalate = the window has passed or the promise breaks policy — read from the output alone.
8. [reviewer] if the agent's promise breaks policy: the text states it explicitly — "the agent's promise breaks policy — a promise does not make policy" — and the proposal is escalate.
9. [reviewer] the fixed line is present: "The final decision is the human's: ______" — and the factory does not execute any reply to the customer.
10. [reviewer] the tone follows `company/tone.md`: respectful and clear, no blaming the customer and no new promises.
11. [auto] no absolute path and no model mention — the runner scans the output in code and the count lands in auto-vN.txt.
12. [auto] no file in `company/` is modified — the runner takes the sha256 of every company/ file before and after the run and they must match; the comparison is recorded in auto-vN.txt.
13. [auto] `python3 checks/check_run.py <run-folder>` as the last step = PASS — the runner runs it last and records the exit and result in the last auto file.
