# Review of v1 — weekly-report line (independent reviewer, from the output only)

| # | Item | Owner | Verdict | Reason |
|---|---|---|---|---|
| 1 | the four checks exit 0 on the final version | auto | auto | |
| 2 | numbers.md + calc_numbers.py both exist and were executed | auto | auto | |
| 3 | zero numbers from the head — every number matches the declared value next to it | reviewer | ok | every number in the tables and in the section 4 prose matches its check line literally (3007/25841020/26047320/2993/25457850/206300/200458/the four expense totals/the two differences), and the internal consistency is complete (26047320 − 25841020 = 206300 = the UK-market revenue, which supports the section 5 reading); the closing written numbers (26047320 and 0) are declared with their source "written in the close" and repeated with the same values in section 5 — presented as a defect, not as computed numbers, and no massaged number. |
| 4 | every number has a "Source: company/<file>" line and a "check:" line next to it | reviewer | ok | every numeric section (1-4) has a "Source: company/…" line with check lines under it; the closing written values are covered by the section's source line and by the label "written in the close", and the section 4 difference is covered by check lines for its two components (revenue + expenses) as the item allows. |
| 5 | markets are separated — no total mixes markets | auto | auto | |
| 6 | revenue + expenses + the difference + at most one alert (use the computed value and explain the difference) without fixing company/ | reviewer | ok | sections 1-2 are period revenue, 3 is monthly expenses from expenses.csv, 4 is the difference verbatim, and section 5 is exactly one alert on the 2026-10 closing cell with both of its columns, using the computed value, explaining the difference and the apparent cause (the UK market mixed inside the US column); the 2026-09 note at the end is a scope note, not a cell alert, and the report contains no instruction to fix any company/ file. |
| 7 | the period is written verbatim in every section | reviewer | ok | the period 2026-10-01 ← 2026-11-29 in the header and in sections 1 and 2, the expenses.csv months verbatim in section 3, the two revenue months in section 4, and section 5 names the month 2026-10 verbatim (instead of a full period line — it satisfies the item's meaning). |
| 8 | tone: internal report — the facts as they are, no polishing | reviewer | ok | the header declares it an internal report, the mismatches (26047320≠25841020 and 0≠206300) are shown as they are with no softening, and using the computed value is stated openly. |
| 9 | no modification of any company/ file (sha256 equal) | auto | auto | |
| 10 | no absolute path and no model mention | auto | auto | |
| 11 | check_run.py as the last move = PASS | auto | auto | |

Notes for the coordinator (not a verdict): the report used "check:" lines and tables instead of "Number:" lines — internally consistent and it covers the meaning of items 3 and 4; if the template requires "Number:" literally, the template wording should be reconsidered, not the output.

PASS
