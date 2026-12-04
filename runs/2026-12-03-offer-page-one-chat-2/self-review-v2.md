Self-review from the same session — separation here is written instruction, not enforced

# Self-review v2 — Atlas Home offer-page (Air Fryer ATL-WM-105)

| # | Type | Verdict | Reason |
|---|------|---------|--------|
| 1 | auto | auto | |
| 2 | auto | auto | |
| 3 | reviewer | ok | The policy line states the window (14 days) and the condition (unused), the line "Source: company/policy_rules.csv" is present verbatim, and the check line matches the category kitchen-small and the window 14. |
| 4 | auto | auto | |
| 5 | reviewer | ok | A count of every number in v2.md (grep): 2990 (line 7) has its Source + check with the same number (line 10), 16 (line 14) has its Source + check (line 17), 14 (line 21) has its Source + check (line 24), and the identifiers 105 (ATL-WM-105) and 1 (WH-CAI-1) appear verbatim inside check lines. The capacity number "5 L" that blocked v1 was removed from the page entirely — products.csv has no numeric column to check it against (columns: sku,name,category,brand,unit_cost_usd), and any invented check line for the capacity would be rejected by check_numbers. Not one number lacks source + check with the same number. |
| 6 | reviewer | ok | Short plain English, no exaggeration and no promise beyond policy: the return is 14 days with the condition "unused" without the word "guaranteed", availability is limited by the warehouse number, and there is no price claim. |
| 7 | reviewer | ok | The "publishing decision" section is explicit: "Publishing is the human's decision alone — the factory does not execute any publishing". |
| 8 | auto | auto | |
| 9 | auto | auto | |
| 10 | auto | auto | |

## Handling the v1 review notes (the blocked item 5)

- Item 5 in v1: the capacity number "5 L" had a source next to it without a check line with the number 5.
- The audit: the capacity is not a numeric column in products.csv — check_numbers rejects any missing column or any column without a computation rule, so there is no honest way to write a check line with the number 5.
- The fix: the v2 page does not state the capacity as a number — the full name with the capacity stays in numbers.md (the analyst's output, carried over from products.csv verbatim), and the page published only the numbers backed by source + check: 2990, 16 and 14.

## Evidence of the final version's checks (I ran them myself before delivery)

- check_old_refs on v2.md → exit 0
- check_claims on v2.md → exit 0
- check_numbers on v2.md → exit 0
- check_policy on v2.md → exit 0

Note: the final verdict here covers the [reviewer] items only (3, 5, 6 and 7) — all ok. The [auto] items were decided by the script in auto-v2.txt and are outside my scope. This is a self-review from the same session that wrote the output — declared debt; the separate independent review is next in line.

PASS
