# Review of v1.md — weekly-report report, month 2026-11

The verdict is based on the output (v1.md) alone. [auto] items were decided by the script — "auto" with no reason.

| # | Type | Verdict | Reason |
|---|---|---|---|
| 1 | auto | auto | |
| 2 | auto | auto | |
| 3 | reviewer | ok | Each of the 8 independent numbers has a "Number:" line and a "check:" line matching it (25457850↔revenue_us_usd=25457850, 25841020, 200458↔revenue_uk_usd=200458, 206300, 2993↔orders_count, 3007, 1806200↔total_usd, 1866500); the four difference numbers are shown as an equation over two verified numbers and their arithmetic is correct (-383170 / -5842 / -14 / -60300) — no number without a declared basis beside it. |
| 4 | reviewer | ok | Every independent number carries "Source: company/finance/month_close.csv" or "company/expenses.csv" + a "check:" line; the difference numbers are explicitly declared "not an independent number — an equation over two verified numbers above" with the equation written out, so no number in the report is orphaned. |
| 5 | auto | auto | |
| 6 | reviewer | ok | The report has: a "revenue for the period" section (US + UK for both months), "expenses", "the difference between the two months", and exactly one warning about the violating 2026-10 revenue cell, adopting the computed value and stating the difference (the difference = the UK revenue value 206300); it says explicitly "no modification of any file in company/ — the detail is in numbers.md" — no file fix proposed in the report. |
| 7 | reviewer | ok | The period is declared verbatim at the top ("month 2026-11 … and the comparison is month 2026-10" with a note that the last day of the sample is 2026-11-29), and every section/table carries the month in its text (US market revenue 2026-11, US market revenue 2026-10, etc.) and the table columns 2026-11 and 2026-10. |
| 8 | reviewer | ok | It says "internal report for management"; the revenue drop is shown negative without softening, the 2026-10 status "closed — has an error" is quoted as-is, and the violating cell is clearly declared — no number massaging. |
| 9 | auto | auto | |
| 10 | auto | auto | |
| 11 | auto | auto | |

PASS
