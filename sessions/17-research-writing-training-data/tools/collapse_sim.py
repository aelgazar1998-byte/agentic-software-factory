#!/usr/bin/env python3
"""collapse_sim - the jar demo for session 17 (PRACTICE TOOL - invented for training).

A model learns to write colors from a jar of 20 marbles (the real data):
red 10, blue 5, green 3, yellow 1, purple 1. Each generation the model draws
20 marbles, and the NEXT model learns from what it drew - not from the real jar.
Three variants, one seeded run, no libraries beyond the standard library:

  baseline    every generation learns only from the previous generation
  anchor      each generation mixes 18 chain draws + 2 draws from the real jar (10 percent real)
  accumulate  never throw away: every generation trains on all jars drawn so far, pooled

Usage: python3 sessions/17-research-writing-training-data/tools/collapse_sim.py
Same seed = same numbers every run.
"""
import random

SEED = 20261203
GENS = 30
DRAWS = 20
ANCHOR_REAL = 2  # real marbles kept per generation in the anchored variant

REAL = {"red": 10, "blue": 5, "green": 3, "yellow": 1, "purple": 1}
COLORS = list(REAL)


def draw(rng, jar, n):
    return rng.choices(COLORS, weights=[jar[c] for c in COLORS], k=n)


def counts(draws):
    out = {c: 0 for c in COLORS}
    for c in draws:
        out[c] += 1
    return out


def vanish_gen(hist):
    """First generation where a color hits zero, {color: gen or None}."""
    first = {}
    for c in COLORS:
        first[c] = None
        for g, jar in enumerate(hist, start=1):
            if jar[c] == 0:
                first[c] = g
                break
    return first


def fmt(jar):
    return ", ".join("%s %d" % (c, jar[c]) for c in COLORS if jar[c] > 0) or "(one color only)"


def main():
    rng = random.Random(SEED)

    # baseline: the chain
    jar = dict(REAL)
    hist = []
    for _ in range(GENS):
        jar = counts(draw(rng, jar, DRAWS))
        hist.append(jar)
    first = vanish_gen(hist)
    dead = [(c, g) for c, g in first.items() if g]
    dead.sort(key=lambda x: x[1])
    print("jar (the real data): " + fmt(REAL) + " - 20 marbles, %d draws per generation, %d generations" % (DRAWS, GENS))
    print()
    print("baseline (each generation learns only from the previous one):")
    for c, g in dead:
        print("  %s vanished at generation %d" % (c, g))
    left = {c: n for c, n in hist[-1].items() if n > 0}
    print("  colors left at generation %d: %d (%s)" % (GENS, len(left), fmt(hist[-1])))
    base_left = len(left)

    # anchor: 18 chain draws + 2 real draws each generation
    rng = random.Random(SEED)
    jar = dict(REAL)
    hist = []
    for _ in range(GENS):
        d = draw(rng, jar, DRAWS - ANCHOR_REAL) + draw(rng, REAL, ANCHOR_REAL)
        jar = counts(d)
        hist.append(jar)
    left = {c: n for c, n in hist[-1].items() if n > 0}
    print()
    print("anchor (each generation: %d chain draws + %d draws from the real jar):" % (DRAWS - ANCHOR_REAL, ANCHOR_REAL))
    print("  colors left at generation %d: %d (%s)" % (GENS, len(left), fmt(hist[-1])))
    anchor_left = len(left)

    # accumulate: the pool only ever grows
    rng = random.Random(SEED)
    pool = dict(REAL)
    hist = []
    for _ in range(GENS):
        pool = {c: pool[c] + n for c, n in counts(draw(rng, pool, DRAWS)).items()}
        hist.append(pool)
    left = {c: n for c, n in hist[-1].items() if n > 0}
    rarest = min(left.values())
    print()
    print("accumulate (never throw away: each generation trains on all jars so far):")
    print("  colors left at generation %d: %d (%s)" % (GENS, len(left), fmt(hist[-1])))
    print("  the rarest surviving color has %d marbles in the final pool" % rarest)
    acc_left = len(left)

    print()
    print("summary: colors left at generation %d - baseline %d, anchor %d, accumulate %d" % (GENS, base_left, anchor_left, acc_left))
    print("lesson: the rare dies first; keeping real data in the mix and never throwing away old jars both slow the fall.")


if __name__ == "__main__":
    main()
