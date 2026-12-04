---
name: return-decision
line: customer service — a return decision sheet: the why is stated, and final approval belongs to the human
---

# The return decision line (customer service)

## Goal
One decision sheet for the ticket: the ticket's facts computed, the policy rule quoted, and a clear proposal (approve/reject/escalate) — **the final decision is the human's**. The factory neither approves nor rejects on its own.

## Inputs
- `company/support_tickets.csv` — the ticket: its date, the agent's promise, the order's delivery date.
- `company/orders.csv` — the delivery date and product type.
- `company/policy_rules.csv` + `company/policies.md` — the return window for the category.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the ticket number + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script computes: the category, the delivery date, the ticket date, the days elapsed, the window, and the agent's promise — and writes `numbers.md` with check lines (format: `check: support_tickets.csv T-3051 promise_days=30`).
3. agent `writer` writes `v1.md`: the case in two lines, the rule verbatim from policies.md, and the proposed-decision line in the mandatory format:
   `Decision: approve|reject|escalate — ticket T-xxxx, N days have passed since delivery, the window is M days (category)`,
   followed by the fixed line: "The final decision is the human's: ______".
4. The four checks — among them `check_policy`: any "Decision: approve" on an expired window = immediate reject.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: **executing the decision (replying to the customer) is the human's call** — the factory sends nothing and replies to no one.

## Accept
- The days elapsed are computed by a script (not mental math) and carry a `check:` line.
- The rule is quoted verbatim from `policies.md` with a `Source:` line for it.
- The decision line uses the mandatory format, and it is stated right after the idea that the final call is the human's.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (execution and reply).
