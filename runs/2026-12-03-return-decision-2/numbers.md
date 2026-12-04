# Numbers for ticket T-3051 — computed by calc_numbers.py from company/ only

no number from your head: every value was read from company/ files or derived arithmetically from them,
and the numbers with a rule at check_numbers carry a `check:` line for recomputation.

## Table

| # | Number | Value |
|---|-------|--------|
| 1 | ticket number | T-3051 |
| 2 | ticket status | open |
| 3 | channel | whatsapp |
| 4 | ticket date | 2026-12-01 |
| 5 | delivery date | 2026-11-10 |
| 6 | days elapsed since delivery | 21 days |
| 7 | category declared in the ticket | personal-care |
| 8 | declared category window | 7 days |
| 9 | excess over the declared category window | 14 days past window close |
| 10 | agent promise | 30 days |
| 11 | agent promise over the declared category window | +23 days |
| 12 | linked order | O-000883 |
| 13 | SKU | ATL-KT-001 |
| 14 | SKU category in products.csv | kitchen-small |
| 15 | SKU category window | 14 days |
| 16 | excess over the SKU category window | 7 days past window close |
| 17 | order total | 300 USD |

## Source + check line under every number

**Ticket date: 2026-12-01**
Source: company/support_tickets.csv (date column, row T-3051)

**Delivery date: 2026-11-10**
Source: company/support_tickets.csv (delivery_date column, row T-3051)
Confirmed a second time from company/orders.csv row O-000883 — exactly the same value.

**Days elapsed since delivery: 21 days**
Source: company/support_tickets.csv — the difference between the two dates in the same row (date 2026-12-01 − delivery_date 2026-11-10), computed by the script.
Dates are not numeric columns, so they have no check line at check_numbers — the row itself
is pinned by the two numbers beside it that carry check lines (agent promise and order total below).

**declared category window (personal-care): 7**
Source: company/policy_rules.csv
check: policy_rules.csv personal-care return_window_days=7

**SKU category window (kitchen-small): 14**
Source: company/policy_rules.csv
check: policy_rules.csv kitchen-small return_window_days=14

**agent promise: 30**
Source: company/support_tickets.csv
check: support_tickets.csv T-3051 promise_days=30

**order total (rule qty × unit_price): 300**
Source: company/orders.csv
check: orders.csv O-000883 total_amount=300

**SKU unit cost: 240**
Source: company/products.csv
check: products.csv ATL-KT-001 unit_cost_usd=240

**excess over the window: 14 days (declared category) / 7 days (SKU category) — the window has passed under both readings**
Source: derived arithmetically — days elapsed (21) − the window from company/policy_rules.csv

**agent promise over the policy window: +23 days**
Source: derived — the agent promise from company/support_tickets.csv − the window from company/policy_rules.csv

## Computed notes (for the writer and the reviewer)

1. The window has passed under both readings: 21 days elapsed against 7 (declared category) and 14 (SKU category).
2. The agent promise (30 days) violates policy under both readings — a promise does not make policy.
3. Category conflict: the ticket declares personal-care, and SKU ATL-KT-001 in company/products.csv has category kitchen-small and a 14-day window. Both windows are shown — the call happens in the decision sheet, not here.
4. Ticket status open — no decision recorded on it.
