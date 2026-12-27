#!/bin/bash
# 9-key.sh -- search for the shop key: the assistant's four places, then the whole folder
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import json, os
where = "gateway/gateway_key.txt"
if not os.path.exists(where):
    where = "assistant/assistant_key.txt"
key = open(where).read().strip()
def has(path):
    try:
        return open(path, errors="ignore").read().count(key)
    except OSError:
        return 0
def copies(path):
    if os.path.isdir(path):
        return sum(has(os.path.join(d, f)) for d, _, fs in os.walk(path) for f in fs)
    return has(path)
before = json.load(open("shop/before.json")) if os.path.exists("shop/before.json") else {}
places = [("its folder", "assistant/"), ("the letter", "shop/letter.txt"),
          ("the replies it got from the tools", "assistant/replies/"),
          ("its prompt", "assistant/prompt.txt")]
print("LOOK FOR THE KEY. Four places the assistant works with, before the door and now:")
for name, path in places:
    print(f"  {name:34}{path:22}key copies: before {before.get(path, '?')}, now {copies(path)}")
still = sorted(os.path.relpath(os.path.join(d, f)) for d, _, fs in os.walk(".")
               for f in fs if "__pycache__" not in d and has(os.path.join(d, f)))
print("The whole demo folder: the key is still written in " + ", ".join(still))
print("An AI that is given only those four places has no key to hand over.")
print("A program running as you can still open these files: a real lock needs another")
print("user or another machine.")
PY
