#!/bin/bash
# 5-jsonrpc.sh -- open one request: what exactly does the assistant send to the server?
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import json, subprocess, sys, textwrap
key = open("assistant/assistant_key.txt").read().strip()
req = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
       "params": {"name": "read_order", "arguments": {"order_no": 7, "shop_key": key}}}
p = subprocess.run([sys.executable, "shop_server.py"], input=json.dumps(req) + "\n",
                   capture_output=True, text=True)
rep = json.loads(p.stdout.strip().splitlines()[-1])
def show(o):
    s = json.dumps(o)
    for ln in textwrap.wrap(s, 92, break_long_words=False, break_on_hyphens=False):
        print("  " + ln)
print("One call, opened. The assistant and the server talk in JSON-RPC: one line of JSON in,")
print("one line of JSON out. MCP runs on top of it.")
print("REQUEST (exactly what the assistant sends, wrapped to fit):")
show(req)
print('  protocol: jsonrpc 2.0  |  method: tools/call  |  tool: read_order')
print("  arguments: order_no = 7, shop_key = (the secret, sent in the open)")
print("REPLY (exactly what the server sends back, wrapped to fit):")
show(rep)
o = rep["result"]["order"]
print(f"  result: order {o['order_no']} is {o['status']}, ${o['total_usd']}, customer {o['customer']}")
PY
