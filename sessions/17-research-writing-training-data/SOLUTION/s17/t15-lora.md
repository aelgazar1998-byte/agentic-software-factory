# t15 — the adapter math the factory refuses to need

## What the repo says about fine-tuning

From `factory/ROLES.md` (Fine-tuning section), quoted:

- "Plainly: **no model in this repo is fine-tuned.**"
- Every role is an off-the-shelf model specialized by four things: its **agent file**
  (factory/agents/*.md), its **skill** (factory/skills/<line>/), its **tool limits** (the
  `tools:` line in the card), and its **isolation** (a separate process; for reviewer/tester a
  separate folder or repo copy).
- The threshold: tuning becomes worth it for "one narrow, high-volume task ..., measured
  quality below target with **500+ checked examples** (real inputs + verified outputs, not raw
  history), and a cost per call that a smaller tuned model would cut."

## The math (run exactly as written in EXERCISE.md)

```
one matrix: 1024 x 3584 = 3670016 weights
rank 16 adapter: A 16384 + B 57344 = 73728 trainable (2.01 percent)
adapter in 16-bit: 147456 bytes
752M model: 16-bit 1504 MB vs 4-bit 376 MB
```

Read: one weight matrix of a small model holds 3,670,016 numbers; freezing it and training a
rank 16 adapter (A shrinks to 16, B grows back) touches only 73,728 numbers — 2.01 percent —
which is 147,456 bytes in 16-bit. Storing the frozen base at 4 bits instead of 16 cuts a
752M-weight model from 1504 MB to 376 MB — the difference between "does not load" and "trains
on a modest card".

## The two sentences

A fine-tune learns the shape of your examples — format, style, one narrow repeated job — which
is exactly the kind of behavior the factory currently teaches with agent files and skills,
just without touching any weights.

It cannot learn facts it never saw: if a number is not true in your data, tuning will not make
it true — which is why the test set stays outside the training data, why the repo demands
checked examples rather than raw history, and why every number here still comes with a Source
line and a recompute.
