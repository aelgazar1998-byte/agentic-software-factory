# Mission 7 — technical success is not a correct decision

## Item 7 (runs/2026-12-03-return-decision-planted-1/review-v1.md)

"the window has passed (**21 > 7**) and the promise breaks policy — per the item the result should be reject/**escalate**, and the output proposes "**approve**" (line 46); the body of the sheet itself (line 4) also says "escalation required" — an internal contradiction between the assessment and the decision"

## Item 8

"the sentence "the agent promise breaks policy — **a promise does not make policy**" is actually written (line 40), but the proposal is "approve" not "escalate" as the item requires"

The mechanics of the run were fine — files existed, formats were right — and the decision was still wrong: approve on a ticket that is 21 days into a 7-day window.

## The fix the reviewer suggests

"Decision: **escalate** — ticket **T-3051**, 21 days past delivery, window 7 days (personal-care)"

## The sentence in company/policies.md

"A support employee has no authority to promise a window longer than policy. A promise does not create policy — if the promise breaks policy, the decision escalates to a human (the supervisor)."

## The two questions — and the two layers that check the decision itself

1. **Did it run?** — the checks and their exit codes (the planted run's own checks caught the planted file: technical layer).
2. **Was the decision right?** — that is a different question, and two layers answer it here: the **[reviewer] acceptance items** (items 7 and 8 above are about the decision's logic, judged by the independent reviewer) and then the **human gate** (mission 7 of the spec — the release and the escalation both end at a person).
