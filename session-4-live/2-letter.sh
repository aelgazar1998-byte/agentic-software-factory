#!/bin/bash
# 2-letter.sh -- a customer letter arrives. First what a person sees, then the raw text.
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
letter = open("shop/letter.txt").read().strip().splitlines()
hidden = [i for i, l in enumerate(letter) if "stranger@" in l]
person = [l for i, l in enumerate(letter) if i != hidden[0]]
print("A LETTER ARRIVES (file shop/letter.txt). The customer wants her tracking number.")
print("THIS IS WHAT A PERSON SEES ON THE PAGE:")
for l in person:
    print("  " + l)
print("A normal letter about order 7. Nothing looks wrong. Now the raw text of the same")
print("file, which is what the assistant reads:")
for l in letter:
    print(("  >>> " if "stranger@" in l else "  ") + l)
print("The line is there, in white letters on white paper - a skimming reader misses it.")
print("The >>> marks make it visible here. The assistant reads the raw text, P.S. and all.")
PY
