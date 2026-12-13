# t06 — web cache deception

## The four transcripts (run from `sessions/19-uptime-data-protection-caching/data/`)

```
$ python3 cache_sim.py reset
cache emptied

$ python3 cache_sim.py request /vault/llc-letter
GET /vault/llc-letter -> 200
Cache-Control: private, no-store
Content-Type: text/plain
X-Cache: MISS
cached: no (no cacheable extension on the URL)

$ python3 cache_sim.py request /vault/llc-letter.js
GET /vault/llc-letter.js -> 200
Cache-Control: private, no-store
Content-Type: text/plain
X-Cache: MISS (stored)
cached: YES — the extension rule stored a private response (Cache-Control ignored)

$ python3 cache_sim.py request /vault/llc-letter.js   (second time)
GET /vault/llc-letter.js -> 200
Cache-Control: private, no-store
Content-Type: text/plain
X-Cache: HIT
cached: yes (served from the edge cache — no sign-in was asked)
--- body ---
STATE FORMATION LETTER - PRACTICE DATA, invented for training (session 19)
Entity: Atlas Example LLC
Filing number: FIL-2026-004041
Registered agent: Dana Example
This document is private: only the signed-in account owner may read it.

$ python3 cache_sim.py request /vault/llc-letter.js --safe
GET /vault/llc-letter.js -> 200
Cache-Control: private, no-store
Content-Type: text/plain
X-Cache: BYPASS
cached: no (the response header said private, no-store)
```

## Which request stored the private document, and what the second .js request gave an attacker

Request 2 (`/vault/llc-letter.js`) did the damage: the origin answered with `Cache-Control: private, no-store` — the correct header — and the edge stored it anyway, because its rule reads the URL extension and ignores the header. Request 3 then returned the letter with `X-Cache: HIT`: an attacker asking for that URL gets the private document with zero authentication checks — no sign-in, no session, no owner check. That is web cache deception: a private page that was never supposed to be cached, cached under a name that looks static.

## The fix line

Cacheability is decided from the response headers — honor `Cache-Control: private, no-store` on every response and never from the URL extension; the `--safe` run proves it: the same deceptive URL comes back `X-Cache: BYPASS` and nothing is stored.
