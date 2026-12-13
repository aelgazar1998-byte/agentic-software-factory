# t04 — credential stuffing and the multiplier

## Script output

```
$ python3 audit_t04.py   (reads data/stuffing_log.csv + data/relatives.csv)

total attempts: 1200
distinct source IPs: 312
failed attempts: 1164
successful logins: 36
distinct accounts taken over: 30
people exposed through the sharing feature: 9795
total exposed (taken over + their matches): 9825
second factor on any hit account: no (column absent)
```

## Did the attacker break anything?

No — nothing was broken: every one of the 36 successful logins used a correct
username and password, reused by those 30 customers on another site that got
breached earlier; the attacker walked in through the front door while the
attempts were spread over 312 addresses so no single IP looked suspicious.

## The two 23andMe lessons this dataset proves

1. **The second factor** — require a second factor (phone code or security
   key): the attacker holding only a correct password reaches nothing, which
   would have stopped all 36 logins (and the log has none — the column is
   absent).
2. **The multiplier** — the "relatives" sharing feature exposes 9,795 people
   through the 30 taken-over accounts, so one weak reused password per account
   turned into 9,825 exposed people — most of them never reused anything.
   Limit what one account can see, or one hit buys an army.
