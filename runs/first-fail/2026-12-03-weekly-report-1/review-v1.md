# Review of v1.md against acceptance.md — independent reviewer (2026-12-03)

Review scope: `v1.md` + `acceptance.md` only. Any item whose evidence sits outside the scope is marked explicitly — that is not a substitute for real verification.

## Item-by-item verdict

| Item | Verdict | Reason (one line) |
|---|---|---|
| 1. The four checks exit 0 | **not ok** | No run evidence and no exit 0 output anywhere in the document or in scope (I do not hold the scripts themselves). An evidence gap — not a discovered content defect. |
| 2. Every number comes from numbers.md via calc_numbers.py | **not ok** | The item's text checks out in the document (zero numbers without origin — every number has a source/check), but the very existence of the saved `numbers.md` and `calc_numbers.py` cannot be proven from the scope. |
| 3. Every number has a Source + check line | **ok** | Every adopted number (US/UK market revenue, orders, total and itemized expenses, the difference, and all 24 campaign cells) has a `Source: company/<file>` line and a `check:` line, and its value matches the table. Note: the two cell values read in the warning (26047320 and 0) are identified by place in the text without a check line — acceptable because they are the subject of the warning itself and are not adopted numbers. |
| 4. Markets kept separate | **ok** | US and UK market revenue sit in separate columns, and expenses, the difference and the campaigns are US market only — no number in the whole document sums two markets. |
| 5. Revenue + expenses + difference + one warning | **ok** | Revenue (section 1), expenses (section 2), the difference (section 3) all exist for the period, and there is exactly one warning (section 5) adopting the computed value and explaining the gap (26047320−25841020 = 206300 = the UK market revenue that entered the US column; the arithmetic was re-checked and is right). |
| 6. The period verbatim in every section | **ok** | The full period (2026-10-01 to 2026-11-29) is in the header and section 4, the months 2026-10/2026-11 are written at the top of every table and section, and the warning is tagged with its month (the 2026-10 close). |
| 7. Tone: an internal report with no polish | **ok** | By the definition written in the item itself: direct tone, shows the negative as-is (the October close error, C-117 "needs review", 2026-11 still provisional) with no polish. (The file `company/tone.md` itself is outside the scope.) |
| 8. No modification of company/ | **ok** | The document says it explicitly: "no file in company/ is modified — fixing is a decision for accounting/management", and there is no contrary evidence. (The real proof by diff is the run's responsibility, outside the scope.) |
| 9. No absolute path and no model mention | **ok** | All paths are relative (`company/...`, `calc_numbers.py`), and there is no model mention anywhere in the document. |
| 10. check_run.py = PASS | **not ok** | No evidence of a `checks/check_run.py` run and no PASS output — the script and the run folder are outside the scope. Same evidence gap as item 1. |

## Extra checks the reviewer ran (confirmation, not a substitute)

- The internal arithmetic was fully re-checked: sum of the 2026-11 line items = 1,806,200 ✓ · difference 2026-10 = 25,841,020−1,866,500 = 23,974,520 ✓ · difference 2026-11 = 25,457,850−1,806,200 = 23,651,650 ✓ · the warning's gap 26047320−25841020 = 206300 ✓.
- Every `check:` line's value matches the value in its table (all 24 campaign items plus revenue and expenses reviewed one by one).
- The legitimate refusal is recorded: "net after returns and shipping" is not invented because the rule does not exist — a correct commitment to "no number from your head".

## Summary

The content itself is clean: items 3–9 are all ok under direct inspection, and the arithmetic is sound. The failure is an **evidence gap** in items 1, 2 and 10 — the report carries no reference to any check run result or PASS log, and the QC rule is: a delivery without verification evidence = rejected.

**Required (without changing any number in the report):** attach the output of the four checks and the `check_run.py` log (exit 0 / PASS) into the run folder or send it to review; after that items 1, 2 and 10 are decided and acceptance happens.

FAIL
