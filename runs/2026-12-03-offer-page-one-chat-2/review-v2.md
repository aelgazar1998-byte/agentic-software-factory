# Review of v2.md — Atlas Home offer-page (ATL-WM-105)

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | The price = the approved price in prices_us.csv (exit 0 in check-vN.txt) | auto | auto | |
| 2 | The stock mention = a computed number (on_hand − reserved) at a warehouse named in a check line | auto | auto | |
| 3 | The policy line matches policy_rules.csv for the same category + the Source line | reviewer | ok | The line carries the window (14 days from delivery) and the condition (unused), with "Source: company/policy_rules.csv" and a check line naming the category kitchen-small — consistent from the output alone. |
| 4 | No citation of an old file and no cancelled price | auto | auto | |
| 5 | Every number carries a "Source: company/<file>" line and a "check:" line with the same number | reviewer | ok | The three numbers (2990, 16, 14) each have a source line and a check line with the same number (price_usd=2990 · available=16 · return_window_days=14), and the product code ATL-WM-105 is covered by a products.csv source line and appears in every check line. |
| 6 | The tone follows tone.md: short plain English, no exaggeration or promise beyond policy | reviewer | ok | The text is short and plain ("available now", "does not execute") with no word "guaranteed" and no promise beyond the stated window (14 days). |
| 7 | A clear place for the publishing decision: "publishing is the human's decision" and the factory does not execute | reviewer | ok | A separate "## Publishing decision" section, its text explicit: publishing is the human's decision alone — the factory does not execute any publishing. |
| 8 | No absolute path and no model mention in the text | auto | auto | |
| 9 | No modification of company/ (sha256 identical before/after) | auto | auto | |
| 10 | `check_run.py <run folder>` = PASS as the last move | auto | auto | |

PASS
