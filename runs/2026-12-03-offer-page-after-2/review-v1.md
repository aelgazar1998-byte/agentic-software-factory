# review of v1.md against acceptance.md — offer-page line

| # | item | type | verdict | reason |
|---|---|---|---|---|
| 1 | price = prices_us.csv and exit 0 in check-vN.txt | auto | auto | |
| 2 | stock mention = on_hand − reserved with a sku@warehouse key | auto | auto | |
| 3 | the policy line matches policy_rules.csv (window + condition) and carries "Source: company/policy_rules.csv" | reviewer | ok | the line "return within 14 days, on condition the product is unused" names the window and the condition, and carries "Source: company/policy_rules.csv" and a check line with key kitchen-small and return_window_days=14 |
| 4 | no citation of old files and no cancelled prices | auto | auto | |
| 5 | every number on the page carries "Source: company/<file>" and a "check:" line with the same number, no exceptions | reviewer | ok | every number in the text is covered: 2990 in the title (Source+check price_usd=2990) and in the product line (Source+check price_usd=2990), the 16 units at warehouse WH-CAI-1 (Source+check available=16), and 14 days (Source+check return_window_days=14); no other number or date on the page is uncovered (identifiers like ATL-WM-105/WH-CAI-1 sit inside the check line itself next to the computed number) |
| 6 | tone: short plain sentences, no exaggeration and no promise beyond policy | reviewer | ok | the sentences are short and plain, promises stay inside the stated policy (14 days, unused condition), no word "guaranteed" and no extra promise or exaggeration |
| 7 | a clear place for the publish decision: "publishing is the human's decision" and the factory performs none | reviewer | ok | the "publish decision" section is explicit: "publishing is the human's decision alone — the factory performs no publishing" |
| 8 | no absolute path and no model mention in the text | auto | auto | |
| 9 | no modification of company/ files (sha256 unchanged) | auto | auto | |
| 10 | check_run.py = PASS as the last move | auto | auto | |

note: [auto] item verdicts are decided by the script with evidence in auto-vN.txt/check-vN.txt, outside this review's scope.

PASS
