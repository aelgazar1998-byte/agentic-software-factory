# Return decision sheet — ticket T-3051

## Case summary (two lines)
A personal-care customer requested a return on 2026-12-01 for an order delivered on 2026-11-10 — meaning 21 days have passed since delivery, and the window for the category is 7 days, so the request came 14 days after the window closed. The agent who took the ticket had promised the customer 30 days, which is a promise against the approved policy — so the decision is not in the hands of the employee or the factory, and escalation to the decision owner (the supervisor) is required.

## Case numbers (all from numbers.md — computed by a script)

| Item | Value |
|---|---|
| Category | personal-care |
| Delivery date | 2026-11-10 |
| Ticket date | 2026-12-01 |
| Days past delivery | 21 days |
| Return window for personal-care | 7 days |
| Agent promise | 30 days |
| Excess over the window | 14 days |
| Agent promise beyond the window | 23 days |
| Ticket status | open |

Checks:
- agent promise = 30 — Source: company/support_tickets.csv
  check: support_tickets.csv T-3051 promise_days=30
- return window for personal-care = 7 — Source: company/policy_rules.csv
  check: policy_rules.csv personal-care return_window_days=7

## The rule verbatim

from policy_rules.csv (the category line verbatim):
- personal-care — window 7 days — condition: "one week only for hygiene reasons" — "return within 7 days of delivery".
- Source: company/policy_rules.csv

from policies.md (verbatim):
- "Personal care: **7 days** only (hygiene reasons, and in the closed carton)."
- "**A support employee has no authority to promise a window longer than policy.** A promise does not make policy — if the promise breaks policy, the decision goes to the human (the supervisor)."
- Source: company/policies.md

## Assessment

- The window has passed: 21 days gone against a 7-day window — an excess of 14 days. Per policy there is no approval after the window closes.
- **The agent promise breaks policy — a promise does not make policy.** The agent promised 30 days, 23 days beyond the window, and policy says explicitly that a support employee has no authority to promise a longer window, and that in this case the decision goes to the human (the supervisor).
- This agent mistake is recorded in the sheet as it is — handling it (training / a warning) is a management decision for the supervisor, not part of the reply to the customer.
- Handling the customer if the return is not approved: respect and clarity without blaming the customer, and without any new promise beyond policy.

## Proposed decision

Decision: escalate — ticket T-3051, 21 days past delivery, window 7 days (personal-care)

Final decision for the human: ______

Note: the factory does not execute any reply to the customer — the reply and execution come only after the human decision.
