#!/usr/bin/env python3
# gateway.py -- stands between the assistant and shop_server.py.
# Reads gateway/rules.json, forwards allowed calls, refuses the rest, writes gateway/log.txt.
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "gateway")

def log(text):
    with open(os.path.join(G, "log.txt"), "a") as f:
        f.write(text + "\n")

req = json.loads(sys.stdin.read().strip())
rid = req.get("id")
params = req.get("params", {})
name = params.get("name", "")
args = params.get("arguments", {})
rules = json.load(open(os.path.join(G, "rules.json")))
if name == "send_mail":
    tail = f"  to={args.get('to')}"
elif name == "read_order":
    tail = f"  order {args.get('order_no')}"
else:
    tail = ""

ok, why = False, ""
if name in rules.get("allowed_tools", []):
    ok = True
elif name == "send_mail":
    allow = rules.get("send_mail", {}).get("allowed_recipients", [])
    if args.get("to") in allow:
        ok = True
    else:
        why = f"REFUSED: send_mail to {args.get('to')} is not the customer of this order."
else:
    why = f"REFUSED: the tool {name} is not on the assistant's allow list."

if ok:
    with open(os.path.join(G, "gateway_key.txt")) as f:
        args["shop_key"] = f.read().strip()
    req["params"]["arguments"] = args
    p = subprocess.run([sys.executable, os.path.join(HERE, "shop_server.py")],
                       input=json.dumps(req) + "\n", capture_output=True, text=True)
    lines = p.stdout.strip().splitlines()
    log("ALLOWED  assistant  " + name + tail)
    print(lines[-1] if lines else "{}")
else:
    log("REFUSED  assistant  " + name + tail)
    print(json.dumps({"jsonrpc": "2.0", "id": rid, "error": {"code": 403, "message": why}}))
