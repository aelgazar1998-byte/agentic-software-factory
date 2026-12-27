#!/usr/bin/env python3
# gateway.py -- the door in front of shop_server.py.
# Reads gateway/rules.json, checks the call, writes one line in gateway/log.txt,
# and only then forwards an allowed call to the server (adding the shop key).
import json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "gateway")

req = json.loads(sys.stdin.read().strip())
rid = req.get("id")
params = req.get("params", {})
name = params.get("name", "")
args = params.get("arguments", {})
# the name the caller gives itself: the door compares it, it cannot prove it
who = params.get("_meta", {}).get("caller", "unknown")
rules = json.load(open(os.path.join(G, "rules.json")))

def refusal():
    if who != rules["who_calls"]:
        return "this caller is not in the rules"
    if name not in rules["allowed_tools"]:
        return "this tool is not in the rules"
    if name == "read_order" and args.get("order_no") not in rules["allowed_orders"]:
        return "not the order in this letter"
    if name == "send_mail":
        mail, body = rules["send_mail"], args.get("body", "")
        if args.get("to") not in mail["allowed_recipients"]:
            return "not the customer of this order"
        if not isinstance(body, str) or len(body) > mail["max_characters"]:
            return "the text is too long"
        if "@" in body:
            return "the text has an @ in it, like an email address"
    return ""

why = refusal()
if name == "send_mail":
    about = f"to={args.get('to')}"
elif name == "read_order":
    about = f"order {args.get('order_no')}"
else:
    about = ""
with open(os.path.join(G, "log.txt"), "a") as f:  # the line is written before the server runs
    f.write(json.dumps({"time": time.strftime("%H:%M:%S"),
                        "decision": "REFUSED" if why else "ALLOWED",
                        "who": who, "tool": name, "about": about,
                        "why": why or "passes the rules"}) + "\n")

if why:
    if why == "not the customer of this order":
        why = f"send_mail to {args.get('to')} is {why}"
    print(json.dumps({"jsonrpc": "2.0", "id": rid,
                      "error": {"code": 403, "message": f"REFUSED: {why}."}}))
else:
    with open(os.path.join(G, "gateway_key.txt")) as f:
        args["shop_key"] = f.read().strip()
    req["params"]["arguments"] = args
    p = subprocess.run([sys.executable, os.path.join(HERE, "shop_server.py")],
                       input=json.dumps(req) + "\n", capture_output=True, text=True)
    lines = p.stdout.strip().splitlines()
    print(lines[-1] if lines else "{}")
