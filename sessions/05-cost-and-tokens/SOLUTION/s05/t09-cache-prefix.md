# t09 — one moving line breaks the cache

Script output on `sessions/05-cost-and-tokens/data/s05_prompts.csv` (prices: input 3.00, cached 0.30, output 15.00 USD per million):

```
variant A (current-time line at the top of the system prompt):
  input 810,000 · cached 0 · hit 0.00% · cost 2.5500 USD
variant B (current-time line moved into the last user message):
  input 810,000 · cached 790,000 · hit 97.53% · cost 0.4170 USD
cost ratio A / B: 6.12
```

Same tokens, same calls — only the position of the one changing line moved, and the bill moved 6.12 times with it.

The sentence: the moving value must live in the last message, so the stable prefix in front of it stays byte-identical and the cache keeps holding 97.53% of the input instead of 0.00%.
