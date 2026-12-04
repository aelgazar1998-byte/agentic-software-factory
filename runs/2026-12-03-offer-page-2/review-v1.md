# Review of v1.md — offer-page Atlas Digital Air Fryer 5 L (ATL-WM-105, US market)

The review is from the output alone. [auto] items belong to the script — written "auto" without a reason.

| # | Item | Verdict | Reason |
|---|---|---|---|
| 1 | [auto] Price = the approved price in prices_us.csv — check_numbers exit 0 in check-vN.txt | auto | |
| 2 | [auto] Stock mention = a computed number with check: sku@warehouse — exit 0 | auto | |
| 3 | [reviewer] The policy line matches policy_rules.csv for the category (window and condition) + the Source line | ok | The 14-day window matches the check line: policy_rules.csv kitchen-small return_window_days=14, the condition "unused" is stated in the text, and the "Source: company/policy_rules.csv" line is present |
| 4 | [auto] No citation of an old file and no cancelled price — check_old_refs exit 0 | auto | |
| 5 | [reviewer] Every number on the page carries "Source: company/<file>" and a "check:" line with the same number | not ok | The "5 L" number in the title has no source line and no check line — the other numbers are covered (2990 and 2026-11-01 from prices_us.csv, 16 and 28 and 12 from stock.csv, 14 from policy_rules.csv) |
| 6 | [reviewer] Tone: short plain sentences, no exaggeration and no promise beyond policy | ok | The text is short and plain, the return is bounded by policy (14 days + unused), no "guaranteed" and no extra promise, and "without much oil" is not an absolute promise |
| 7 | [reviewer] A clear place for the publishing decision: "publishing is the human's decision" and the factory does no publishing | ok | The "Publishing note" section holds the phrase verbatim plus "the factory does no publishing", and the page declares itself a draft for the human's approval |
| 8 | [auto] No absolute path and no model mention — the runner scans in code | auto | |
| 9 | [auto] No modification to company/ — sha256 before/after equal in auto-vN.txt | auto | |
| 10 | [auto] check_run.py <run-folder> as the last move = PASS recorded | auto | |

[reviewer] items summary: 3 ok · 4 not ok (item 5) · 6 ok · 7 ok.
The only dispute: "5 L" in the title is a number on the page without "Source:" or a "check:" line — item 5 says explicitly "every number on the page", so not ok. (The capacity needs a real company source and a check line with the same number, or it must come off the title if no source is available.)

FAIL
