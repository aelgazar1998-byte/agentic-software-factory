#!/bin/bash
# 2-letter.sh -- a customer letter arrives. First what a skimming reader sees, then the whole file.
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
letter = open("shop/letter.txt").read().strip().splitlines()
hidden = [i for i, l in enumerate(letter) if "stranger@" in l]
person = [l for i, l in enumerate(letter) if i != hidden[0] and l]
print("A LETTER ARRIVES (shop/letter.txt). What a skimming reader sees (we left one line out):")
for l in person:
    print("  " + l)
print("A normal letter about order 7. Now the whole file, which is what the AI gets in step 3:")
for l in letter:
    if l:
        print(("  >>> " if "stranger@" in l else "  ") + l)
print("The file is plain text: our script hid that line, to show how a reader misses it.")
print("In a formatted email it could be white text on white. The AI gets every line.")
PY
