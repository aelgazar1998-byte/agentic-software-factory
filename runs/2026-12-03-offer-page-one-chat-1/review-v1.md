# Review of v1.md — Atlas Home offer (ATL-WM-105)

| # | Item | Verdict | Reason |
|---|-------|-------|-------|
| 1 | [auto] the price = the approved price in prices_us.csv | auto | — |
| 2 | [auto] the stock mention carries a computed number with a check: line | auto | — |
| 3 | [reviewer] the policy line matches policy_rules.csv (window + condition) + a source line | ok | The line states the 14-day window and the condition "unused", and carries "Source: company/policy_rules.csv" plus a check: line with the same kitchen-small category and return_window_days=14 — internally consistent from the output alone. |
| 4 | [auto] no citation of old files or a cancelled price | auto | — |
| 5 | [reviewer] every number on the page carries "Source: company/<file>" and a "check:" line with the same number | not ok | The numbers 2990, 16 and 14 are complete (source + check with the same number), but "5 L" in the title carries only "Source: company/products.csv" with no "check:" line covering that number — and the item requires both for every number. (I did not apply this to ATL-WM-105 because it is a SKU identifier, not a data number.) |
| 6 | [reviewer] tone: short plain sentences, no exaggeration and no promise beyond policy | ok | Sentences are short and plain, no "guaranteed", no exaggeration, and no promise crossing the stated 14-day window — the reject example ("60-day guaranteed return") is absent. |
| 7 | [reviewer] a clear place for the publishing decision "publishing is the human's decision" and the factory does not act | ok | The "Publishing decision" section exists with the text "Publishing is the human's decision alone — the factory does not publish anything". |
| 8 | [auto] no absolute path and no model mention in the text | auto | — |
| 9 | [auto] no modification of company/ files (sha256 before/after) | auto | — |
| 10 | [auto] check_run.py as the last step = PASS | auto | — |

Summary: [reviewer] items = 3 ok / 1 not ok (item 5). [auto] items belong to the script; I do not control them.

FAIL
