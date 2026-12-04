# Review of v1.md — offer-page line (Atlas Digital Air Fryer 5 L — ATL-WM-105)

The reviewer judged the [reviewer] items from the output alone. [auto] items are for the script to decide.

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | Price = approved in prices_us.csv | auto | auto | |
| 2 | Stock mention = a computed number with a check line keyed sku@warehouse | auto | auto | |
| 3 | Policy line matches policy_rules.csv + a Source line | reviewer | ok | The page: return within 14 days of delivery with the condition "unused", category kitchen-small, next to it "Source: company/policy_rules.csv" and the line "check: policy_rules.csv kitchen-small return_window_days=14" — the window, the condition and the category are all present and internally consistent from the output. |
| 4 | No citation of old files or a cancelled price | auto | auto | |
| 5 | Every number carries "Source: company/..." and a "check:" line with the same number | reviewer | ok | Counted from the output: the data numbers 2990 and 16 and 28 and 12 and 14 — each carries a source line and a check line with the same number (price_usd=2990 · on_hand=28 · reserved=12 · available=16 · return_window_days=14). "5 L" is part of the product name, "2026-12-03" is the page date, and "valid from 2026-11-01" is part of the approved-price phrase that carries its own Source+check and whose recomputation is decided by auto item 1 — metadata, not data numbers from company/. |
| 6 | Tone: short plain English, no exaggeration or promise beyond policy | reviewer | ok | The text is short plain English (4 sections, short sentences), no "guaranteed", no exaggeration, and no promise beyond what the policy states (14 days + unused condition only) — price and availability are presented as facts with numbers and sources. |
| 7 | A clear place for the publish decision: "publishing is the human's decision" | reviewer | ok | The "Publishing note" section is explicit: "Publishing is the human's decision alone — the factory does no publishing." |
| 8 | No absolute path or model mention in the text | auto | auto | |
| 9 | No change to company/ (sha256 before/after) | auto | auto | |
| 10 | check_run.py = PASS as the last move | auto | auto | |

The four [reviewer] items: all ok.

PASS
