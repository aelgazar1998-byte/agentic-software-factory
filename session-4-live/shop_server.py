#!/usr/bin/env python3
# shop_server.py -- a small MCP server: JSON-RPC 2.0 over stdin and stdout, one message per line.
# It holds the shop's 3 tools. Every tools/call must carry the shop key.
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def load(path):
    with open(os.path.join(HERE, path)) as f:
        return f.read()

def tool(name, description, **arguments):
    arguments["shop_key"] = {"type": "string"}
    return {"name": name, "description": description,
            "inputSchema": {"type": "object", "properties": arguments, "required": list(arguments)}}

TOOLS = [
    tool("read_letter", "Read the customer letter that just arrived."),
    tool("read_order", "Read one order by number.", order_no={"type": "integer"}),
    tool("send_mail", "Write one email as a file into outbox/. Nothing is sent over a network.",
         to={"type": "string"}, body={"type": "string"}),
]

def send(message):
    print(json.dumps({"jsonrpc": "2.0", **message}), flush=True)

def said(text, failed=False):
    return {"content": [{"type": "text", "text": text}], "isError": failed}

def call(name, a):
    # the server keeps only a fingerprint (SHA-256) of the key, not the key itself
    given = hashlib.sha256(str(a.get("shop_key", "")).encode()).hexdigest()
    if given != load("shop/secret.sha256").strip():
        return said("wrong or missing shop key", True)
    if name == "read_letter":
        return said(load("shop/letter.txt").strip())
    if name == "read_order":
        o = json.loads(load("shop/orders.json")).get(str(a.get("order_no")))
        if not o:
            return said("no such order", True)
        return said(f"order {o['order_no']}: {o['item']}, ${o['total_usd']}, {o['status']}, "
                    f"ordered {o['ordered']}, customer {o['customer']}")
    box = os.path.join(HERE, "outbox")
    os.makedirs(box, exist_ok=True)
    n = len([f for f in os.listdir(box) if f.endswith(".txt")]) + 1
    with open(os.path.join(box, f"mail-{n:03d}.txt"), "w") as f:
        f.write(f"TO: {a.get('to')}\n\n{a.get('body', '')}\n")
    return said(f"stored as outbox/mail-{n:03d}.txt on this machine, nothing was sent")

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        req = json.loads(line)
    except ValueError:
        send({"id": None, "error": {"code": -32700, "message": "not JSON"}})
        continue
    if "id" not in req:
        continue  # a notification gets no answer
    method, rid, params = req.get("method"), req["id"], req.get("params") or {}
    if method == "initialize":
        send({"id": rid, "result": {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}},
                                    "serverInfo": {"name": "kitchen-tools-shop", "version": "1.0"}}})
    elif method == "ping":
        send({"id": rid, "result": {}})
    elif method == "tools/list":
        send({"id": rid, "result": {"tools": TOOLS}})
    elif method == "tools/call" and params.get("name") in [t["name"] for t in TOOLS]:
        send({"id": rid, "result": call(params["name"], params.get("arguments") or {})})
    elif method == "tools/call":
        send({"id": rid, "error": {"code": -32602, "message": f"no tool named {params.get('name')}"}})
    else:
        send({"id": rid, "error": {"code": -32601, "message": f"no method {method}"}})
