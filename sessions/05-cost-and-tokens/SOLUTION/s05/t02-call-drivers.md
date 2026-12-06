# t02 — the three drivers of one task

Script output on `sessions/05-cost-and-tokens/data/s05_calls.csv` (prices: input 3.00, cached 0.30, output 15.00 USD per million):

```
turns: 12
total input tokens: 342,200
total cached tokens: 309,100
cache hit: 90.33%
session cost with caching: 0.2595 USD
same cost with 0% cache hit: 1.0941 USD
ratio: 4.22
```

The three cost drivers, in order: the number of input tokens, then the share of them the cache holds (90.33% here — lose it and the same task costs 4.22 times more), then the turn count.
