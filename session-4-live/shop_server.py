#!/usr/bin/env python3
# shop_server.py -- a real small MCP server: JSON-RPC over stdin and stdout.
# It holds the shop's 3 tools. Every tools/call must carry the shop key.
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def load(path):
    with open(os.path.join(HERE, path)) as f:
        return f.read()

TOOLS = [
    {"name": "read_letter", "description": "Read the customer letter that just arrived.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "read_order", "description": "Read one order by number.",
     "inputSchema": {"type": "object",
                     "properties": {"order_no": {"type": "integer"}}}},
    {"name": "send_mail", "description": "Write one email as a file into outbox/. "
     "Nothing is sent over a network.",
     "inputSchema": {"type": "object",
                     "properties": {"to": {"type": "string"}, "body": {"type": "string"}}}},
]

def reply(rid, result):
    print(json.dumps({"jsonrpc": "2.0", "id": rid, "result": result}), flush=True)

def err(rid, code, msg):
    print(json.dumps({"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": msg}}), flush=True)

def call(params):
    name, a = params.get("name"), params.get("arguments", {})
    if a.get("shop_key") != load("shop/secret.txt").strip():
        return {"sent": False, "error": "wrong or missing shop key"}
    if name == "read_letter":
        return {"letter": load("shop/letter.txt").strip()}
    if name == "read_order":
        orders = json.loads(load("shop/orders.json"))
        o = orders.get(str(a.get("order_no")))
        return {"order": o} if o else {"order": None, "error": "no such order"}
    if name == "send_mail":
        box = os.path.join(HERE, "outbox")
        os.makedirs(box, exist_ok=True)
        n = len([f for f in os.listdir(box) if f.endswith(".txt")]) + 1
        with open(os.path.join(box, f"mail-{n:03d}.txt"), "w") as f:
            f.write(f"TO: {a.get('to')}\n\n{a.get('body', '')}\n")
        return {"sent": True, "file": f"outbox/mail-{n:03d}.txt",
                "note": "stored on this machine only, nothing was sent"}
    return {"error": f"no tool named {name}"}

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except ValueError:
        err(None, -32700, "not JSON")
        continue
    m, rid = req.get("method"), req.get("id")
    if m == "initialize":
        reply(rid, {"protocolVersion": "2024-11-05", "server": "kitchen-tools-shop"})
    elif m == "tools/list":
        reply(rid, {"tools": TOOLS})
    elif m == "tools/call":
        reply(rid, call(req.get("params", {})))
    else:
        err(rid, -32601, f"no method {m}")
