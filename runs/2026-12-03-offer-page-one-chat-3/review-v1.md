# Review of v1.md — against acceptance.md ([reviewer] items only)

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | price = the approved one in prices_us.csv | [auto] | auto | — |
| 2 | stock availability = a number computed by a check line | [auto] | auto | — |
| 3 | the policy line matches policy_rules.csv for the same category + source stated | [reviewer] | ok | The line in the page: 14-day window + "unused" condition, and the check line names the category kitchen-small (consistent with the air fryer), and it carries "Source: company/policy_rules.csv" — all elements present and consistent inside the output |
| 4 | no citation of old files and no cancelled price | [auto] | auto | — |
| 5 | every number carries "Source: company/<file>" + a "check:" line with the same number | [reviewer] | not ok | Count from the output: 2990 ✓ and 16 ✓ and 14 ✓ each have source+check with the same number, but "5 L" in the title is a number with no check line carrying it (no products.csv check line has capacity=5) — if that number were wrong nothing would catch it; also the repeated "16" in the order section appears with no source/check next to it |
| 6 | tone: short simple English sentences, no exaggeration and no promise beyond policy | [reviewer] | ok | short simple sentences, no "guaranteed" and no extra promise — the return is written with the same policy window and condition, and "order before it runs out" is light urgency, not a promise beyond policy |
| 7 | a clear place for "publishing is the human's decision" and the factory does not publish | [reviewer] | ok | a "publish gate" section exists and says it explicitly, both parts |
| 8 | no absolute path or model mention in the text | [auto] | auto | — |
| 9 | no modification of company/ files | [auto] | auto | — |
| 10 | check_run.py as the last step = PASS | [auto] | auto | — |

Side note (not an item): the "publish gate" section says the numbers are "copied from the numbers.md of the same run" — an internal file named inside a page aimed at a customer, and that is a call for the decision owner before publishing; no verdict on it here.

FAIL
