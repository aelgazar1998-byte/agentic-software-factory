# Review of v2.md — against acceptance.md

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | price = the approved one in prices_us.csv (check_numbers exit 0) | auto | auto | — |
| 2 | availability = a computed on_hand − reserved number with the sku@warehouse key | auto | auto | — |
| 3 | the policy line matches policy_rules.csv for the category (window + condition) + a source line | reviewer | ok | the "Returns" section names the kitchen-small category, the 14-day window and the "unused" condition, and carries "Source: company/policy_rules.csv" and a check line with the same category and value — every required element is in the output. |
| 4 | no citation of old files and no cancelled price (check_old_refs exit 0) | auto | auto | — |
| 5 | every number carries a "Source: company/" line and a "check:" line with the same number | reviewer | ok | counted the quantities on the page: 2990 (source prices_us + check price_usd=2990) · 16 (source stock.csv + check available=16) · 14 (source policy_rules + check return_window_days=14) — all complete; the other visible strings (ATL-WM-105 · WH-CAI-1) are product/warehouse codes, not quantities, and every section names its source. |
| 6 | tone: short plain sentences, no exaggeration and no promise beyond policy | reviewer | ok | the text is short and plain ("order now while it is still there"); returns are copied with their limits (14 days + condition) without "guaranteed" or stretching; the "limited quantity" urgency is tied to a computed availability number (16), not empty hype. |
| 7 | a clear "publishing is the human's decision" place and the factory never publishes | reviewer | ok | a standalone "## Publishing decision" section whose text is verbatim: "publishing is the human's decision alone — the factory never publishes". |
| 8 | no absolute path and no model mention in the text | auto | auto | — |
| 9 | no company/ file modified (sha256 before/after) | auto | auto | — |
| 10 | checks/check_run.py as the last move = PASS | auto | auto | — |

Reviewer note: the edit note at the bottom of the page confirms that the two numbers rejected in the previous round (capacity, validity date) were removed, and no new number entered the page without a check line.

PASS
