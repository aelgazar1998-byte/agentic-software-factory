# t03 — rate limit by user, not by IP

## Script output (data/office_ip_requests.csv — PRACTICE DATA, 48 requests)

```
policy A (10/min per IP): allowed 20 / blocked 28 / innocent users blocked: 8
policy B (token bucket per user): allowed 26 / blocked 22 / innocent users blocked: 0
  user alice (tier free) blocked at t=2 s — no token left; next refill in 28 s
  user alice (tier free) blocked at t=25 s — no token left; next refill in 5 s
  alice: allowed 4, blocked 2
  bob: allowed 6, blocked 0
  carol: allowed 6, blocked 0
dave (no account) blocked under B: 20
```

## Which policy punished the shared office IP?

Policy A. The three co-workers share 203.0.113.9; under the per-IP window the office's 18 requests hit the 10-per-minute wall together and 8 innocent requests were blocked — people punished for their address, not for their behavior. Policy B counted each user against her own bucket: alice alone felt her free tier (2 tokens, +2 every 30 s), bob and carol passed untouched, innocent blocked = 0. Dave (no account) still meets the per-IP fallback: 20 of his 30 blocked.

## What alice sees at her second blocked request

The retry time: at t=2 s the answer is "no token left — next refill in 28 s"; at t=25 s it is "next refill in 5 s". A burst is allowed when she has tokens, and the wait is short and visible — the mobile lock screen idea: a few tries, then a timed pause, never a silent wall.

## The one-line lesson

A speed governor per identity keeps the server stable, fair and available: the shared Wi-Fi never closes anyone out, and the abuser without an identity still hits the IP fallback.
