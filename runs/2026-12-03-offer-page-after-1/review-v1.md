# Review of v1.md against acceptance.md

| # | Item | Type | Verdict | Reason |
|---|---|---|---|---|
| 1 | The price = the approved price in prices_us.csv + check_numbers exit 0 | auto | auto | — |
| 2 | Stock mention = a computed number with a check line keyed sku@warehouse | auto | auto | — |
| 3 | The policy line matches policy_rules.csv (window and condition) + a Source line | reviewer | ok | The page names the category kitchen-small and the 14-day window matches check: policy_rules.csv kitchen-small return_window_days=14, the condition "unused" is stated, and it carries "Source: company/policy_rules.csv" (lines 25–28). |
| 4 | No citation of an old file and no cancelled price | auto | auto | — |
| 5 | Every number carries "Source:" + a "check:" line with the same number — title, product line and dates included | reviewer | ok | Every number on the page has a Source + check with the same number: 2990 in the title (lines 3–4), ATL-WM-105 on the product line (lines 9–10), 2990 in the price (15–16), WH-CAI-1 and 16 in availability (21–22), 14 in returns (27–28) — no number is left uncovered and no date is written on the page. |
| 6 | The tone: short, direct English sentences, no exaggeration and no promise beyond policy | reviewer | ok | Sentences are short and plain, no exaggeration; the return is stated with its condition ("unused") inside the policy window of 14 days — no promise like "guaranteed" and no widened window. |
| 7 | A clear place for the publishing decision: "publishing is the human's decision" and the factory does not publish | reviewer | ok | The "## Publishing" section is explicit: "publishing is the human's decision alone — the factory does not publish" (lines 30–31). |
| 8 | No absolute path and no model mention | auto | auto | — |
| 9 | No modification of company/ files (sha256 before/after) | auto | auto | — |
| 10 | checks/check_run.py = PASS as the last move | auto | auto | — |

PASS
