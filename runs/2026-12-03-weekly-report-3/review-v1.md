# Review v1 — the weekly-report report against acceptance.md

| # | Owner | Item (short) | Verdict | Reason |
|---|---|---|---|---|
| 1 | [auto] | the four checks exit 0 | auto | |
| 2 | [auto] | numbers from numbers.md / calc_numbers.py | auto | |
| 3 | [reviewer] | zero numbers from your head | ok | every number matches its declared value next to it (the computed/written columns) and its check line — the agreeing numbers (2993/3007 · 25457850 · 200458 · totals 1806200/1866500) are exact, the differences (-14 · -383170 · -60300 · -322870 · -5842) are each the subtraction of their verified components, and the two mismatched cells (26047320 vs 25841020 · 0 vs 206300) are flagged openly, not massaged. |
| 4 | [reviewer] | every number carries Source + check | ok | every section has "Source: company/<file>" and check lines for its components, and the differences state they are subtractions of verified components above — the only numbers without a check are context dates/periods (2026-10-01←2026-11-29), not report numbers. |
| 5 | [auto] | markets kept separate | auto | |
| 6 | [reviewer] | revenue + expenses + difference + warning, and company/ is never fixed | ok | revenue (US market in section 5-2 and UK market in section 5-3) and expenses (section 5-4, with UK derivation refused openly) and the difference (section 5-5) are all present for the requested period; each broken cell (revenue_us_usd 2026-10 · revenue_uk_usd 2026-10) has one warning that adopts the computed value and states the gap, and the report says the company file is not touched — there is no instruction anywhere to fix company/ files. |
| 7 | [reviewer] | the period verbatim in every section | ok | every section heading, every table row value and every check line writes 2026-11 and 2026-10 in the same format from the first line of the report to the last, with no abbreviation and no other date. |
| 8 | [reviewer] | tone: internal report, the facts as they are | ok | the tone is dry and internal: the drop is written as a decline with no softening, the mismatch is written openly as "does not match — the computed value wins", and the unverifiable months (2026-09) and the missing UK expenses are neither blamed nor guessed at — no polish. |
| 9 | [auto] | company/ untouched (sha256) | auto | |
| 10 | [auto] | no absolute path / model mention | auto | |
| 11 | [auto] | check_run.py = PASS at the end | auto | |

Review notes (not decisive): items 3 and 4 were verified from the output alone using an internal table instead of a literal "Number:" line — the substance (a declared value next to the number + a check line + zero conflicts) is complete. Reading tone.md itself is not available in the review folder, so the tone verdict comes from the output alone.

PASS
