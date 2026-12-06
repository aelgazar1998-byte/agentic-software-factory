# t10 — trim a tool result once, at entry

Measurements on `sessions/05-cost-and-tokens/data/s05_tool_result.txt`:

```
original length: 6400 characters
kept:  first 800 + last 800 = 1600 characters
note:  4800 characters removed
saved: 75.0%
```

The trimmed result is saved next to this file as `t10-trimmed.txt` — first 800 characters, the note line `4800 characters removed`, last 800 characters.

Why never re-trim the old results before every request: editing a stored message changes it, and the cache only discounts input that is byte-identical from the first byte — so everything after the first edited message gets billed as new input. Trim each new result once, when it enters, and leave the stored history untouched.
