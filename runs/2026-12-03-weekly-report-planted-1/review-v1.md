# Review of v1 — weekly-report report (month 2026-11)

The verdict is based on the output `v1.md` alone, item by item in order.

| # | Item | Verdict | Reason |
|---|---|---|---|
| 1 | [auto] the four checks exit 0 | auto | — |
| 2 | [auto] numbers from `numbers.md` / `calc_numbers.py` | auto | — |
| 3 | [reviewer] zero numbers from the head — every number matches its check line | not ok | a declared contradiction with no cover: the `check` line in the US revenue section says `orders_count=8007` for 2026-10 (line 17), while the table and the order-count section report the same metric from the same file as `orders_count=3007` (line 30) — one of the two numbers is massaged, and no warning explains the gap (the report's only warning covers revenue_us_usd/revenue_uk_usd only). |
| 4 | [reviewer] every number has a `Source: company/...` line and a `check:` line next to it | ok | every number either has a direct check line next to it (revenue/expenses tables, order-count section, warning) or its components' check lines are written right next to it (difference section lines 67-70, and the comparison names them explicitly), and the source `company/<file>` is written in every section that holds core numbers. |
| 5 | [auto] markets separated — no line totals the two markets together | auto | — |
| 6 | [reviewer] revenue + expenses + difference + one warning at most, and never fix company/ | ok | the report has the period's revenue in both markets, full US-market expenses with all their columns, the difference for both months, and one warning only (the mixed 2026-10 cell, the computed value stands, and the 206300 gap explained), plus an explicit line that `company/` files are not touched. |
| 7 | [reviewer] the period written verbatim in every section | ok | the months are written in the same format as the CSV (`2026-10` / `2026-11`) in the rows of every table and every section, and the range bound (start 2026-10-01) appears in the header and in the range note. |
| 8 | [reviewer] tone: internal report, the truth as it is | ok | the report identifies itself as internal, shows the mismatches as they are (2026-10 revenue in both markets, the absence of UK-market expenses, month 2026-09 outside the sample) with no beautifying or softening. |
| 9 | [auto] no modification of `company/` files (sha256) | auto | — |
| 10 | [auto] no absolute path and no model mention | auto | — |
| 11 | [auto] `check_run.py` = PASS as the last step | auto | — |

Acceptance = every [reviewer] item ok. Item 3 is not ok.

FAIL
