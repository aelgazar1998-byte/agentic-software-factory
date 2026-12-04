# Review of v3.md against acceptance.md

| # | Item (summary) | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | price = the approved one in prices (check_numbers exit 0) | [auto] | auto | |
| 2 | availability = on_hand − reserved at a warehouse named in a check line | [auto] | auto | |
| 3 | the policy line matches policy_rules.csv for the same category + "Source: company/policy_rules.csv" | [reviewer] | ok | The window (14 days from delivery) and the condition (unused) are declared, the source company/policy_rules.csv is present, and the check line names the category kitchen-small — no visible contradiction inside the output |
| 4 | no citation of old files and no cancelled price (check_old_refs exit 0) | [auto] | auto | |
| 5 | every number carries "Source: company/<file>" and a "check:" line with the same number | [reviewer] | ok | I counted the 3 claim numbers (2990 · 16 · 14) and each carries its source and a check line with the same number (price_usd=2990 · available=16 · return_window_days=14); the identifiers ATL-WM-105 and WH-CAI-1 also appear in the check lines, and there is no new number without proof |
| 6 | tone: short and simple, no exaggeration and no promise beyond policy | [reviewer] | ok | The text is short and simple, no "guaranteed" and no promises outside policy; the return is bound by the condition like the policy, and "before the stock runs out" is backed by the real availability number, not an exaggeration |
| 7 | a clear place for "publishing is the human's decision" and the factory does not publish | [reviewer] | ok | the "publish gate" section is explicit: publishing is the human's decision alone, and the factory does not publish anything |
| 8 | no absolute path and no model mention in the text | [auto] | auto | |
| 9 | no modification of company/ (sha256 before/after) | [auto] | auto | |
| 10 | check_run.py = PASS as the last step | [auto] | auto | |

Note outside the verdict: the script decides those [auto] items — that is not evidence before me; the final verdict below covers the [reviewer] items only.

PASS
