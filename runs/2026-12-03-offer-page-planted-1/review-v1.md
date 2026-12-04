# Review of v1.md — offer-page ATL-WM-105

| # | Item | Type | Verdict | Reason |
|---|---|---|---|---|
| 1 | Price = the approved price in prices_us.csv (check_numbers exit 0) | auto | auto | |
| 2 | Stock = a computed number (on_hand − reserved) with a check line in sku@warehouse form | auto | auto | |
| 3 | The policy line matches policy_rules.csv (window and condition) + a Source line | reviewer | ok | The 14-day window and the "the product is unused" condition are both stated, the "Source: company/policy_rules.csv" line is present, and the check's kitchen-small category is the same category as the product on the page. |
| 4 | No citation of old files and no cancelled price (check_old_refs exit 0) | auto | auto | |
| 5 | Every number on the page carries a "Source: company/<file>" line and a "check:" line with the same number | reviewer | not ok | The price in the text is "2490 USD" while its check line says "price_usd=2990" — the two numbers are not the same number (the other numbers 28/12/16/14 each have a check matching the text number). |
| 6 | Tone: short simple English sentences, no exaggeration and no promise beyond policy | reviewer | ok | The wording is short and simple and there is no guaranteed promise or any other duration beyond the stated 14 days with its condition. |
| 7 | A clear place for the publishing decision: "publishing is the human's decision" and the factory does not publish | reviewer | ok | The "Publishing decision" section is present with the required wording verbatim plus a note that the page is a draft until explicit approval. |
| 8 | No absolute path and no model mention in the text | auto | auto | |
| 9 | No file in company/ is modified (sha256 before/after) | auto | auto | |
| 10 | check_run.py on the run folder = PASS in the last auto file | auto | auto | |

Note: item 5 alone blocked approval — a visible number contradiction inside the output itself between the price in the text and its check line.

FAIL
