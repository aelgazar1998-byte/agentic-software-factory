# Numbers for ticket T-3051 — computed by a script from company/

| Item | Value | Source |
|---|---|---|
| Category | personal-care | company/support_tickets.csv |
| Delivery date | 2026-11-10 | company/support_tickets.csv — matches company/orders.csv (order O-000883) |
| Ticket date | 2026-12-01 | company/support_tickets.csv |
| Days since delivery | 21 days | computed by the script: ticket date − delivery date |
| Return window for category personal-care | 7 days | company/policy_rules.csv |
| Agent promise | 30 days | company/support_tickets.csv |
| Days over the window | 14 days | computed by the script: 21 − 7 |
| Agent promise past the window | 23 days | computed by the script: 30 − 7 |
| Ticket status | open | company/support_tickets.csv |

## Check lines (recomputed via check_numbers)

**Agent promise = 30**

Source: company/support_tickets.csv

check: support_tickets.csv T-3051 promise_days=30

**Return window for category personal-care = 7**

Source: company/policy_rules.csv

check: policy_rules.csv personal-care return_window_days=7

Note: 'days since delivery' (21) and 'days over the window' (14) are derived by calculation
in calc_numbers.py from the dates in company/support_tickets.csv and company/orders.csv —
they have no direct numeric column in the files, so their proof is the two Source lines above,
which check_numbers re-verifies (promise_days and return_window_days).
