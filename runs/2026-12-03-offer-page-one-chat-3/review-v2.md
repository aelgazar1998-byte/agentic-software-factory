# Review of v2.md — item by item against acceptance.md

| # | Item (short) | Verdict | Reason |
|---|---|---|---|
| 1 | price = prices_us.csv for the same date | auto | |
| 2 | the stock mention = a number computed by a check line with an sku@warehouse key | auto | |
| 3 | the policy line matches policy_rules.csv (window + condition) and carries its source | ok | The text says 14 days + condition "the product is unused", and the check line names the same category kitchen-small and return_window_days=14, and "Source: company/policy_rules.csv" is present. |
| 4 | no citation of an old file and no cancelled price | auto | |
| 5 | every number carries "Source: company/<file>" and a "check:" line with the same number | not ok | Counting the page numbers: 2990 ✓ (source + check with the same number), 16 ✓ (source + check), 14 ✓ (source + check) — but "five liters" (capacity 5) has only "Source: company/products.csv" next to it, and there is no "check:" line with the number 5 for products.csv. |
| 6 | tone per tone.md: short simple English sentences, no exaggeration and no promise beyond policy | ok | The sentences are short and simple, no word "guaranteed" and no promise beyond policy — the return is stated with its window and condition, and the urgency phrase "before the stock runs out" is consistent with the declared stock number (16). |
| 7 | a clear place for the publish decision: "publishing is the human's decision" and the factory does not publish | ok | a "publish gate" section exists and says explicitly "publishing is the human's decision alone — the factory does not publish anything". |
| 8 | no absolute path and no model mention in the text | auto | |
| 9 | no modification of company/ (sha256 before/after) | auto | |
| 10 | check_run.py as the last step = PASS | auto | |

Summary on the [reviewer] items (3, 5, 6, 7): item 3 ok and item 5 not ok (the "five liters" capacity with no check line) — acceptance requires every item ok.

FAIL
