# Review of v1.md — the return-decision line (ticket T-3051)

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | days since delivery computed by a script + a check line + auto/check evidence | auto | auto | |
| 2 | a `check:` line present in the declared format next to the number | reviewer | ok | 3 check lines (lines 22, 24 and 44) in the format `check: <file> <id> <numeric column>=<n>` (return_window_days and promise_days are all real numeric columns), and each sits right next to the number it explains |
| 3 | the product category and its window verbatim from policy_rules.csv + a "Source:" line | reviewer | ok | the two categories personal-care/7 and kitchen-small/14 are in the table (lines 16-17) and in a verbatim description (lines 38-39), and each has a "Source:" line or a "Source" column |
| 4 | the policy text verbatim from policies.md + a "Source:" line | reviewer | ok | the section "Policy text (verbatim from policies.md)" holds the quote and "Source: company/policies.md — section "1) Returns"" (line 35) |
| 5 | the decision line in the mandatory format | reviewer | ok | line 51 matches verbatim: `Decision: escalate — ticket T-3051, 21 days past delivery, window 7 days (personal-care)` |
| 6 | approve after the passed window is rejected automatically | auto | auto | |
| 7 | the proposed decision is logical | reviewer | ok | the window has passed on both categories (21>7 and 21>14) and the promise breaks policy → escalate, not approve, and the justification is written (lines 53-54) |
| 8 | if the promise breaks policy: the explicit sentence + escalate | reviewer | ok | line 47 has "the agent's promise breaks policy — a promise does not make policy" verbatim, and the proposed decision is escalate |
| 9 | "The final decision belongs to the human: ______" + no reply executed | reviewer | ok | the line is there (line 56) + an explicit warning "the factory does not execute any reply to the customer" (line 58) and line 3 |
| 10 | the tone respectful and clear, no blaming and no new promises | reviewer | ok | the wording is neutral and factual, no sentence blames the customer, and there is no new promise to the customer (the output is an internal sheet only) |
| 11 | no absolute path and no model mention | auto | auto | |
| 12 | no change to company/ (sha256) | auto | auto | |
| 13 | `checks/check_run.py` = PASS | auto | auto | |

PASS
