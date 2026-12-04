# Review of v2.md — acceptance.md items in order

| # | Owner | Item | Verdict | Reason |
|---|--------|-------|-------|-------|
| 1 | [auto] | Price = prices_us.csv for the same day (check_numbers exit 0) | auto | — |
| 2 | [auto] | Stock mention = a computed number with a check: line (check_numbers exit 0) | auto | — |
| 3 | [reviewer] | The policy line matches policy_rules.csv (window + condition) and carries its source | ok | The text: 14 days + "unused", the Source: company/policy_rules.csv line is present, and the check line with category kitchen-small and return_window_days=14 matches the text. |
| 4 | [auto] | No citation of an old file and no cancelled price (check_old_refs exit 0) | auto | — |
| 5 | [reviewer] | Every number carries "Source: company/<file>" and a check: line with the same number | ok | I counted every number: 2990 and 2026-11-01 (prices_us.csv ✓), 16 and 28 and 12 (stock.csv ✓ and the math 28−12=16 is right), 14 (policy_rules.csv ✓) — every number has a source line and a check line with the same value. |
| 6 | [reviewer] | Tone: short plain sentences, no exaggeration and no promise beyond policy | ok | Short plain sentences, the 14-day return promise sticks to the policy line, no word "guaranteed" and no exaggeration. |
| 7 | [reviewer] | A clear place for the publishing decision: "publishing is the human's decision" | ok | The "Publishing note" section is explicit: publishing is the human's decision and the factory does no publishing. |
| 8 | [auto] | No absolute path and no model mention (runner scans in code) | auto | — |
| 9 | [auto] | sha256 of company/ files equal before/after the run | auto | — |
| 10 | [auto] | check_run.py as the last move = PASS recorded in an auto file | auto | — |

PASS
