# GENERIC — the "service/return decision" line (no specific company)

This is the line in general form — it fits customer service, HR approvals, return requests, exceptions of any kind. The applied version is in `EXAMPLE.md`.

## The idea
The agent that says "sure, we will refund you" on its own is the most dangerous employee in the company. This line separates the three: **facts computed by a script, the rule written down, and the final decision with the human.** The agent proposes; it does not decide.

## Inputs (general form)
- The case: a ticket/request with dates (incident date, request date).
- The approved rule: windows/conditions read automatically (a table of categories and windows — not a paragraph of prose).
- Any promises actually made (important: a promise that crossed its limit is recorded as it is).

## Roles and deliverables
| Who | Delivers | Why |
|---|---|---|
| coordinator | brief with the case + acceptance criteria | the case is pinned to an identity |
| analyst | the math: days elapsed and the window | mental math is the root of the error |
| writer | the decision sheet | facts + rule + proposal in the mandatory format |
| checks | PASS/FAIL with the reason | any "approve" on an expired window is rejected immediately |
| reviewer | independent judgment | sees only the sheet and the criteria |
| human | the final decision and execution | approve, reject, and reply to the customer — all in the human's hands |

## Checks (general form)
1. Days elapsed = today's date − the incident date, computed by a script and carrying a check line.
2. The rule is read from an approved table (the category window) and carries a source.
3. The proposal line uses a fixed, parseable format (approve/reject/escalate + the math).
4. Any approval after the window has ended = immediate automatic reject.

## The human decision
That is nearly the whole line: the agent produces a sheet, and the human decides and delivers. Even a proposed rejection passes before their eyes.

## What breaks the line
- An employee promise bigger than policy ("we will refund you in 30 days" and the window is 7) — a promise does not make policy, but someone must still decide with their own hands.
- Estimating the days ("two or three days") when the true number is 21 days.
- Automatic approval without a human — this line exists mainly to prevent that.

## How to move it to another department
1. Turn your rules into a machine-readable table (category → window → condition).
2. Write a check that computes the duration and compares it to the window.
3. Enforce a fixed proposal format, and make the check reject any approval that breaks it.
4. Copy `_template` — and keep the line "the final decision is the human's" fixed in every output.
