# Ticket T-3051 numbers — computed from company/ only (calc_numbers.py)

Everything here was read from company/ files by this script — no number from outside the files.

## Table

| # | Item | Value |
|---|-------|--------|
| 1 | ticket number | T-3051 |
| 2 | ticket status | open |
| 3 | channel | whatsapp |
| 4 | category declared on the ticket | personal-care |
| 5 | linked order | O-000883 |
| 6 | SKU | ATL-KT-001 |
| 7 | delivery date | 2026-11-10 |
| 8 | ticket date | 2026-12-01 |
| 9 | days since delivery | 21 days |
| 10 | return window of the declared category | 7 days |
| 11 | days past the window | 14 days after the window closed |
| 12 | agent promise (days) | 30 days |
| 13 | agent promise vs the policy window | +23 days beyond the window |
| 14 | days since delivery within the agent promise? | yes |
| 15 | SKU category in products.csv | kitchen-small |
| 16 | SKU category window in policy_rules.csv | 14 days |
| 17 | order total | 300 (verified by the qty × unit_price rule) |

## Detail — under every number: its source and its check line

**1) Days since delivery: 21 days**
Source: company/support_tickets.csv (the ticket row: the columns date=2026-12-01 and delivery_date=2026-11-10)
Computed by the script as the difference between the two dates of the same row — it is not a numeric column in the file, so there is no check line for it. The row itself is proven by the numeric number next to it (items 10 and 12).

**2) Delivery date: 2026-11-10**
Source: company/support_tickets.csv
Confirmed again from company/orders.csv (the same value in the order row — the script rejects a mismatch).

**3) Ticket date: 2026-12-01**
Source: company/support_tickets.csv

**4) Return window of the declared category (personal-care): 7 days**
Source: company/policy_rules.csv
check: policy_rules.csv personal-care return_window_days=7

**5) Agent promise: 30 days**
Source: company/support_tickets.csv
check: support_tickets.csv T-3051 promise_days=30

**6) Order total: 300 (the qty × unit_price rule recomputes it)**
Source: company/orders.csv
check: orders.csv O-000883 total_amount=300

## Computed notes (for the writer and the reviewer)

1. The window has passed: 21 days since delivery and the window is 7 days — 14 days past it.
2. The agent promise (30 days) is larger than the policy window (7 days) by 23 days — and a promise does not make policy.
3. Possible category conflict: the ticket declares category personal-care, but SKU ATL-KT-001 has category kitchen-small in products.csv and a window of 14 days in policy_rules.csv. Both numbers are shown — deciding belongs to the decision sheet, not here.
4. Ticket status open — no decision recorded on it yet.
