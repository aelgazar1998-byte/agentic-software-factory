# t06 — paid access: the webhook that lies

## Script output

```
$ python3 audit_t06.py   (reads data/webhook_events.jsonl + data/webhook_secret.txt)

total events: 37
valid signature: 28
missing signature: 4
bad signature: 5
must be rejected (missing + bad): 9
duplicate event ids: ['evt_ref_0003']
refund event totals by id: {'evt_ref_0003': 298.0}
extra refund caused by the duplicate (USD): 149.00
```

## The rule for missing or unverified signatures

An event whose signature header is missing or fails verification is not a real
event from our provider — reject it before any money moves; the 4 missing and
5 forged events here (9 total) would otherwise unlock paid subscriptions
without a payment.

## Idempotency — and why the duplicate proves you don't get to choose

Idempotency means the same action processed twice gives the same result as
processed once: record every processed event id and skip repeats. The provider
delivered `evt_ref_0003` twice and the naive listener refunded twice —
298.00 USD paid out where 149.00 USD is correct, an extra 149.00 USD lost to a
duplicate. In the event-driven world duplicates and reordering are guaranteed
at scale, so you do not get to choose: every handler must be idempotent.
