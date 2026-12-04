Self-review from the same session — separation here is written instruction, not enforced

| # | Item (short) | Verdict | Reason |
|---|---|---|---|
| 1 | price = prices_us.csv for the same day | auto | |
| 2 | stock mention = a computed number with a check line using the sku@warehouse key | auto | |
| 3 | the policy line matches policy_rules.csv (window + condition) and carries its source | ok | The text says 14 days from delivery + the condition "unused"; the check line names the same category kitchen-small and return_window_days=14, and "Source: company/policy_rules.csv" is present — it matches the kitchen-small row in the file. |
| 4 | no citation of an old file and no cancelled price | auto | |
| 5 | every number carries a "Source: company/<file>" line and a "check:" line with the same number | ok | Counting the page's numbers: only 3 numbers — 2990 (Source + check with the same number), 16 (Source + check), 14 (Source + check). The capacity number that failed in v2 was removed from the page entirely (the edit note explains the reason: it has no numeric column to verify against in company_rules). ATL-WM-105, WH-CAI-1 and kitchen-small are identifiers, not claim numbers — the same treatment the earlier reviews passed. |
| 6 | the tone follows tone.md: short, direct sentences, no exaggeration and no promise beyond policy | ok | Short plain sentences; no word "guaranteed" and no promise beyond policy — returns is stated with its window and condition, and the urgency phrase "before the stock runs out" is consistent with the published stock number (16). |
| 7 | a clear place for the publishing decision: "publishing is the human's decision" and the factory does not publish | ok | The "publishing gate" section is present and says explicitly "publishing is the human's decision alone — the factory does not publish anything". |
| 8 | no absolute path and no model mention in the text | auto | |
| 9 | no modification of company/ (sha256 before/after) | auto | |
| 10 | check_run.py at the end = PASS | auto | |

Fix for the v2 failure cause (item 5): instead of adding a check line for the capacity — which would fail the automated check because products.csv has no numeric capacity column and no computation rule for it — the capacity was removed from the page entirely. The same solution that passed on the regular offer-page line (runs/2026-12-03-offer-page-1/v2.md), where the independent reviewer confirmed it with PASS.

Summary on the [reviewer] items (3, 5, 6, 7): all four are ok. The [auto] items' verdict belongs to the script and to the runner's auto/check files.

PASS
