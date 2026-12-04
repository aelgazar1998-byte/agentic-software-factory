# review of v1.md against acceptance.md

| # | Item (short) | Type | Verdict | Reason |
|---|---|---|---|---|
| 1 | elapsed days computed by a script and passing check: | auto | auto | — |
| 2 | check: line present in the declared format next to the number it explains | reviewer | ok | four check: lines in the declared format (v1.md:24,27,36,39 — policy_rules ×2, support_tickets promise_days=30, orders total_amount=300), each attached directly to the number it explains, and each a real numeric column. |
| 3 | product category and its window verbatim from policy_rules.csv, each with "Source:" | reviewer | ok | the personal-care and kitchen-small rows are quoted verbatim as full CSV rows (v1.md:22,25) with "Source: company/policy_rules.csv" right beside them (v1.md:23,26). |
| 4 | short policy text from policies.md verbatim, with "Source:" | reviewer | ok | the text is quoted as a block quote attributed to the returns section of company/policies.md (v1.md:12-16) with "Source: company/policies.md" (v1.md:18), and it is internally consistent with the rest of the output (7 days, counted from the delivery date, no longer promise allowed). |
| 5 | decision line in the mandatory format | reviewer | ok | v1.md:45 matches the template verbatim: Decision: escalate — Ticket T-3051, 21 days since delivery, window 7 days (personal-care). |
| 6 | rejects any "approve" after the window passed (check_policy exit 0) | auto | auto | — |
| 7 | the proposed decision is logical (passed/violating → reject/escalate) | reviewer | ok | the window is closed under both readings (21 ≥ 7 and 21 ≥ 14) and the promise violates policy (30 > 7); escalate is the correct branch of the rule; approve is explicitly ruled out (v1.md:43). |
| 8 | if the promise breaks policy: the explicit phrase + escalate | reviewer | ok | the phrase "the agent's promise breaks policy — a promise does not make policy" is present verbatim and in bold (v1.md:43), and the proposal is escalate (v1.md:45). |
| 9 | the fixed line "the final decision is the human's" + no execution | reviewer | ok | the line is present verbatim (v1.md:55), and the header declares the stance against automated execution: "the factory does not execute any reply to the customer" (v1.md:3). |
| 10 | tone: respectful and clear, no blaming the customer and no new promises | reviewer | ok | the blame is aimed at the employee's promise, not at the customer (v1.md:43,50); no new promise anywhere in the text; the tone note is declared with its tone.md source (v1.md:53). |
| 11 | no absolute path and no model mention | auto | auto | — |
| 12 | no company/ file modified (sha256) | auto | auto | — |
| 13 | final check_run.py = PASS | auto | auto | — |

[reviewer] items: 8 of 8 ok.

PASS
