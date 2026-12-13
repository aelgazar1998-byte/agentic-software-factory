# t13 — run the collapse

Tool: `sessions/17-research-writing-training-data/tools/collapse_sim.py` (PRACTICE TOOL —
invented for training). Run twice, output identical both times (seeded run — same numbers
every run).

## The full output

```
jar (the real data): red 10, blue 5, green 3, yellow 1, purple 1 - 20 marbles, 20 draws per generation, 30 generations

baseline (each generation learns only from the previous one):
  purple vanished at generation 1
  yellow vanished at generation 4
  green vanished at generation 10
  blue vanished at generation 17
  colors left at generation 30: 1 (red 20)

anchor (each generation: 18 chain draws + 2 draws from the real jar):
  colors left at generation 30: 5 (red 3, blue 3, green 3, yellow 2, purple 9)

accumulate (never throw away: each generation trains on all jars so far):
  colors left at generation 30: 5 (red 314, blue 194, green 87, yellow 18, purple 7)
  the rarest surviving color has 7 marbles in the final pool

summary: colors left at generation 30 - baseline 1, anchor 5, accumulate 5
lesson: the rare dies first; keeping real data in the mix and never throwing away old jars both slow the fall.
```

## The three answers

1. Purple vanished first — at generation 1. It and yellow hold 1 marble each in the real jar;
   a 1-in-20 color can easily go undrawn in one sample, and once it is missing from the jar
   the next generation learns from, it can never come back. The rare dies first: yellow
   followed at generation 4, green at 10, blue at 17, until the baseline ended in one color
   (red 20) — nothing left to vary, the chain has nowhere to escape.
2. The guards: mixing 2 real marbles into every generation (the 10 percent real anchor) kept
   all 5 colors alive at generation 30; accumulate — pooling every jar ever drawn, never
   throwing old data away — also kept all 5 colors, with the rarest surviving color at
   7 marbles. Summary: baseline 1, anchor 5, accumulate 5.
3. "Just draw more" is not a guard: a bigger jar drawn from the same shrinking distribution
   only delays the fall — the diversity is already gone, and volume cannot restore a color
   that is no longer being produced. The guards are real data kept in the mix and old data
   never discarded.
