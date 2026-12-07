# t05 — open weights and a local engine: what may leave, what never does (idea 13)

## What the machine actually holds (counted, not assumed)

```
import csv
for f in ['customers', 'staff', 'support_tickets']:
    print(f, len(list(csv.DictReader(open('company/%s.csv' % f)))))
```

Output:

```
customers 1800
staff 120
support_tickets 120
```

Private by inspection of the headers: customers.csv (name, email per row — 1800 of them),
staff.csv (120 employees), support_tickets.csv (120 customer conversations).
This is the data that must not leave the machine.

## The policy I wrote for this repo

1. Company data stays local. If a role must touch customers.csv, staff.csv or
   support_tickets.csv, it runs on a local engine — factory/delegation/local.md names the
   use case directly: air-gapped data that must not leave the machine.
2. Local is for the mechanical roles first: analyst and brief-check (the local card says
   exactly that). Price: $0 per token, paid back in wall-clock time and more FAIL rounds.
3. Never local: the reviewer — a weak engine there defeats the point of independent
   scrutiny (the card's own warning), and independence is the factory's core rule.
4. Hosted roles never receive the raw private files: the writer gets numbers.md (computed
   values), the reviewer gets the output + acceptance.md — the context each role sees is
   already the privacy control.
5. The honest line about open weights: a hosted API is a mind you rent; weights you serve
   yourself are the part you actually own. The repo's answer to both: the checks decide
   acceptance, so no engine — rented or owned — can bluff its way through.

Run on a local engine, the same acceptance applies: `RUN_CLI_ANALYST="claude -p --model <your-local-tag>" python3 tools/run_line.py weekly-report` — one env var, no code change (tools/run_line.py override order).
