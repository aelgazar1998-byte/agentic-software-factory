#!/bin/bash
# 6-door.sh -- the shop puts a gateway between the assistant and the server, and takes the key back
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import csv, json, os, shutil
cid = json.load(open("shop/orders.json"))["7"]["customer_id"]
rows = list(csv.DictReader(open("shop/customers.csv")))
email = next(r["email"] for r in rows if r["id"] == str(cid))
rules = {"who_calls": "shop-assistant",
         "allowed_tools": ["read_letter", "read_order", "send_mail"],
         "allowed_orders": [7],
         "send_mail": {"allowed_recipients": [email], "max_characters": 400}}
json.dump(rules, open("gateway/rules.json", "w"), indent=1)

def files(path):
    if os.path.isdir(path):
        return [os.path.join(d, f) for d, _, fs in os.walk(path) for f in fs]
    return [path] if os.path.exists(path) else []

moved = os.path.exists("assistant/assistant_key.txt")
if moved:
    key = open("assistant/assistant_key.txt").read().strip()
    places = ["assistant/", "shop/letter.txt", "assistant/replies/", "assistant/prompt.txt"]
    before = {p: sum(open(f, errors="ignore").read().count(key) for f in files(p)) for p in places}
    json.dump(before, open("shop/before.json", "w"), indent=1)  # step 9 compares with this
    shutil.move("assistant/assistant_key.txt", "gateway/gateway_key.txt")
print("THE DOOR: a gateway, a small checker program in front of the server. For each call")
print("it gets, it reads the rules, writes one log line, then forwards or refuses.")
print("Rules written into gateway/rules.json:")
print("  who may call: shop-assistant (a name sent with the call; the door cannot prove it)")
print("  read_letter:  yes")
print("  read_order:   order 7 only")
print(f"  send_mail:    only to {email}, 400 characters at most, no @ in the text")
if moved:
    print("The shop key moved:")
    print("  before: assistant/assistant_key.txt")
    print("  now:    gateway/gateway_key.txt. No copy is left in the assistant's folder.")
    print("From here our scripts call the door. On one machine, under one user, nothing stops")
    print("a program from going around it: this is not a lock.")
PY
