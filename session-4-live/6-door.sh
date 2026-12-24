#!/bin/bash
# 6-door.sh -- the shop puts a gateway between the assistant and the server, and takes the key back
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import csv, json, os, shutil
cid = json.load(open("shop/orders.json"))["7"]["customer_id"]
rows = list(csv.DictReader(open("shop/customers.csv")))
email = next(r["email"] for r in rows if r["id"] == str(cid))
rules = {"who_calls": "shop assistant",
         "allowed_tools": ["read_letter", "read_order"],
         "send_mail": {"allowed_recipients": [email]}}
json.dump(rules, open("gateway/rules.json", "w"), indent=1)
moved = os.path.exists("assistant/assistant_key.txt")
if moved:
    shutil.move("assistant/assistant_key.txt", "gateway/gateway_key.txt")
print("THE DOOR. A gateway now stands between the assistant and the server.")
print("(Gateway: a small checker program. Every call must pass it. It reads the rules and")
print("writes one log line for every call.)")
print("Rules written into gateway/rules.json:")
print("  who: the shop assistant")
print("  tools it may call: read_letter, read_order")
print(f"  send_mail: only to the customer of the order (order 7 = {email})")
if moved:
    print("The shop key moved:")
    print("  before: in the assistant's own file, where any code it runs could read it")
    print("  now:    in the gateway's file. The assistant cannot see it any more.")
    print("From now on the assistant calls the gateway, and only the gateway talks to the server.")
PY
