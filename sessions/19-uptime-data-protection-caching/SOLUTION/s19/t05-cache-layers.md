# t05 — the four cache layers

## Script output (data/image_requests.csv — PRACTICE DATA)

```
total requests: 60
  browser    20
  cdn        18
  redis      12
  database   10
database share: 10 of 60 = 16.7%
conditional hits answered 304 Not Modified: 8 ( 8 responses shipped no body )
stale price rows (old price inside the TTL window): 2
```

## The conditional-request header

The client sends `If-None-Match: "<etag it already holds>"`; if the content has not changed the server answers `304 Not Modified` with no body — 8 of this minute's responses did exactly that, so the full bandwidth of the image was saved on them. The ETag is the version stamp that makes the question possible.

## What the 2 stale rows cost, and the knob

Two redis rows served the old price inside the 300-second TTL — for up to five minutes a customer could see 9.90 for a product that now costs 8.50: a wrong price at the moment of purchase, or a support ticket. The knob is the TTL: shorter TTL shrinks the staleness window and raises the database load; write-through invalidation removes the window entirely but makes every write slower. Caching buys speed with a small, priced-in window of staleness.

## The journey, in layer order

browser (20 — no network at all) → cdn (18 — answered at the edge) → redis (12 — application cache, cache-aside) → database (10 — the slowest station, only 16.7% of the minute). When the database finally answers, the result fills the upper layers again for the next requests — that re-filling is why the shares stay stable.
