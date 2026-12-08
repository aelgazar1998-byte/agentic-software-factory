# Mission 2 — mask the tokens yourself

## 1. The run

```
python3 sessions/11-interfaces-structured-outputs-mcp/tools/mask_sim.py
```

```
vocabulary: 42 tokens (26 letters + 10 digits + 6 punctuation)
schema:     {"value":"<number>"}   demo path: {"value":"-4.5"}
step | allowed | masked | sampled | output so far
   0 |       1 |     41 |       { | {
   1 |       1 |     41 |       " | {"
   2 |       1 |     41 |       v | {"v
   3 |       1 |     41 |       a | {"va
   4 |       1 |     41 |       l | {"val
   5 |       1 |     41 |       u | {"valu
   6 |       1 |     41 |       e | {"value
   7 |       1 |     41 |       " | {"value"
   8 |       1 |     41 |       : | {"value":
   9 |       1 |     41 |       " | {"value":"
  10 |      13 |     29 |       - | {"value":"-
  11 |      13 |     29 |       4 | {"value":"-4
  12 |      13 |     29 |       . | {"value":"-4.
  13 |      13 |     29 |       5 | {"value":"-4.5
  14 |      13 |     29 |       " | {"value":"-4.5"
  15 |       1 |     41 |       } | {"value":"-4.5"}
number-region steps: 5 (each allowed 13 tokens, masked 29 incl. all 26 letters)
RESULT: generated {"value":"-4.5"} in 16 steps — 0 schema-violating outputs possible; vocabulary 42, letters masked in the number region: 26.
```

## 2. Read the table

- **Vocabulary:** 42 tokens (26 letters + 10 digits + 6 punctuation).
- **Step 0:** exactly 1 token allowed (`{`), 41 masked — an output outside the schema cannot even begin.
- **Number region (steps 10-14):** 13 tokens allowed (the 10 digits, `-`, `.`, and the closing `"`), 29 masked — and the masked 29 include all 26 letters, plus `{`, `}`, and `:`. This is the DevDay "value: number" example: after `"value":"` the letters `abcd...` simply cannot be generated, whatever their probabilities were.
- **Result:** the string `{"value":"-4.5"}` came out in 16 steps and 0 schema-violating outputs were possible at any step — not because the model behaved, but because the breaking choices were removed before sampling. The mask table is also updated as the output grows (autoregressive): the allowed set at each step depends on what was already written.

## 3. Why a regex is not enough

A regex cannot count nested braces at arbitrary depth — matching an open brace to its close needs memory, and a regex has none; that is why the schema is first compiled into a context-free grammar (which runs on a stack), and the grammar then drives the per-step mask.
