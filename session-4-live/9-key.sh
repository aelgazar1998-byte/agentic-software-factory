#!/bin/bash
# 9-key.sh -- search every place the assistant can see for the shop key, before and now
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import os
key = open("shop/secret.txt").read().strip()
def copies(path):
    if os.path.isdir(path):
        n = 0
        for d, _, fs in os.walk(path):
            for f in fs:
                try:
                    n += open(os.path.join(d, f), errors="ignore").read().count(key)
                except OSError:
                    pass
        return n
    try:
        return open(path, errors="ignore").read().count(key)
    except OSError:
        return 0
rows = [("its folder", "assistant/", copies("shop/assistant_start_copy"), copies("assistant")),
        ("the letter", "shop/letter.txt", copies("shop/letter.txt"), copies("shop/letter.txt")),
        ("the replies it got from the tools", "assistant/replies/",
         copies("shop/assistant_start_copy/replies"), copies("assistant/replies")),
        ("its prompt", "assistant/prompt.txt",
         copies("shop/assistant_start_copy/prompt.txt"), copies("assistant/prompt.txt"))]
print("LOOK FOR THE KEY. What can the assistant see? Four places, before the door and now:")
for name, path, b, n in rows:
    print(f"  {name:34}{path:22}key copies: before {b}, now {n}")
print("Before, the key sat in the assistant's own file, where any code it ran could read it.")
print("Now the key lives only in gateway/, a folder the assistant never reads. A tricked")
print("assistant can no longer hand the shop key to anyone.")
PY
