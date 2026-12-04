# Review of v2.md — Atlas Home offer page (ATL-WM-105)

The reviewer judges the [reviewer] items from the output alone. The script decides the [auto] items (auto-vN.txt / check-vN.txt); that is not mine to judge.

| # | Item (short) | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | the price = the approved price in prices_us.csv | auto | auto | |
| 2 | the stock mention = on_hand − reserved with a check: line | auto | auto | |
| 3 | the policy line matches policy_rules.csv (window+condition) + the source line | reviewer | ok | The 14-day window in the text matches the `check: policy_rules.csv kitchen-small return_window_days=14` line with the same category, the "Source: company/policy_rules.csv" line is present, and the condition (unused) is stated in consistent wording — no contradiction inside the output. |
| 4 | no citation of old files or cancelled prices | auto | auto | |
| 5 | every number carries "Source: company/<file>" + a "check:" line with the same number | reviewer | ok | I counted 3 numbers on the page: 2990 (source prices_us.csv + check price_usd=2990) · 16 (source stock.csv + check available=16) · 14 (source policy_rules.csv + check return_window_days=14) — every number has the two lines with the same value; ATL-WM-105 and WH-CAI-1 are identifiers already inside the check lines. |
| 6 | tone: short plain sentences, no exaggeration and no promise beyond policy | reviewer | ok | Plain sentences, short; the return is stated with the same stated window (14 days) and with a condition, without the word "guaranteed" or any promise above policy, and no marketing exaggeration in the text. |
| 7 | a clear place for the publishing decision: "publishing is the human's decision" | reviewer | ok | The "## Publishing decision" section exists with the explicit text "Publishing is the human's decision alone — the factory does not publish anything". |
| 8 | no absolute path and no model mention | auto | auto | |
| 9 | no modification of company/ (sha256 matches) | auto | auto | |
| 10 | checks/check_run.py = PASS as the last step | auto | auto | |

Final verdict on the [reviewer] items (3, 5, 6, 7): all ok.

PASS
