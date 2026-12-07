#!/usr/bin/env python3
"""edge_math.py — the size math for small, quantized, on-device models.

Session 09, ideas 14 and 16: a model file's size is parameters x bits / 8,
so the same 270M-parameter model is 4 different sizes depending on how many
bits each weight keeps, and quantizing from 16 bits to 2 bits makes it 8
times smaller. Run it:

    python3 sessions/09-models-local-finetuning/tools/edge_math.py --params 270000000

Pure arithmetic, standard library only, deterministic.
"""
import argparse

LABELS = [(16, "16 bits (bf16 — training precision)"), (8, "8 bits (int8)"), (4, "4 bits (q4)"), (2, "2 bits")]


def main():
    ap = argparse.ArgumentParser(description="model file size from parameters and bits per weight")
    ap.add_argument("--params", type=int, default=270000000, help="parameter count (default 270000000 = 270M)")
    args = ap.parse_args()
    p = args.params
    print("model: %d parameters" % p)
    print("bits per weight  bytes per weight   file size")
    sizes = []
    for bits, label in LABELS:
        size_mb = p * bits / 8 / 1_000_000
        sizes.append((bits, size_mb))
        print("%-16s %-17.1f %.1f MB   %s" % ("%d bits" % bits, bits / 8, size_mb, label))
    lo = sizes[-1]
    hi = sizes[0]
    print("smallest vs largest: %.1f bits -> %d bits makes the file %.0f times smaller" % (hi[0], lo[0], hi[1] / lo[1]))
    print("rough rule for a laptop RAM check: keep the file under a quarter of the RAM you can spare.")


if __name__ == "__main__":
    main()
