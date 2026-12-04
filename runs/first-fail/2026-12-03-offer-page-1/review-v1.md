# Review of v1.md against acceptance.md

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | price = the approved price in prices_us.csv and exit 0 in check-vN.txt | auto | auto | |
| 2 | stock mention = a computed number with a check line keyed sku@warehouse | auto | auto | |
| 3 | the policy line matches policy_rules.csv for the category (window+condition) and has its source | reviewer | ok | category declared kitchen-small, the 14-day window matches the check line itself (return_window_days=14), condition "unused" stated, and the source present |
| 4 | no citation of old files and no cancelled price | auto | auto | |
| 5 | every number on the page carries a "Source" and a "check:" line with the same number | reviewer | not ok | the "5.5 L" number in the title (product capacity from products.csv) has its source but no "check:" line contains 5.5 — the rest is covered (950 · 18 · 95 · 14, and code ATL-AC-030 present in every check line) |
| 6 | tone: short plain English, no exaggeration and no promise beyond policy | reviewer | ok | short plain language, prices and quantities factual, return bound to 14 days + unused, and no promise like "guaranteed" or a longer window |
| 7 | a clear place for the publish decision "publishing is the human's decision" | reviewer | ok | an explicit line after the divider: "publishing is the human's decision alone" + "the factory has no publishing tool" |
| 8 | no absolute path and no model mention in the text | auto | auto | |
| 9 | no modification of company/ (sha256 before/after) | auto | auto | |
| 10 | check_run.py as the last step = PASS | auto | auto | |

[reviewer] item count: 4 — ok 3 · not ok 1 (item 5).

FAIL
