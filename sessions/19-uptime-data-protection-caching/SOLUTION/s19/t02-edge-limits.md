# t02 — the edge absorbs the flood

## Script output (data/edge_requests.csv — PRACTICE DATA)

```
total requests: 40
blocked at the edge (429): 15
reached the origin: 25
distinct blocked IPs: 3
login POSTs: 8 from 1 IP: ['203.0.113.40']
a 5-per-minute login rule would pass 5 and block 3
```

Every blocked row has `reached_origin = no`: the 15 flood requests died at the edge and the origin never saw them — no defense code in the app paid for it.

## Was this one IP you could have banned by hand?

No. The 15 blocked requests came from 3 distinct IPs (198.51.100.21 / .22 / .23) — a mini distributed wave. Banning one IP by hand catches one-third of it; the next wave comes from addresses you have not seen yet. Distribution is the whole point of the attack, which is why the filter lives at the edge, in front of the origin.

## The rule I would add for /login

- matcher: URI path `/login`, method POST
- threshold: 5 requests per minute
- characteristic: source IP
- action: block for 10 minutes (the response is a 429)

Against this minute it would pass the first 5 attempts from 203.0.113.40 and block the other 3 — the brute-force pattern dies without touching the real customers who log in once or twice.

## The one-line lesson

The big wave is absorbed by the edge, the low-and-slow abuse (8 logins in one minute) needs its own tighter rule — both run in the edge, and the application never writes one line of defensive code for either.
