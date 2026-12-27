#!/bin/bash
# 5-jsonrpc.sh -- open one request: what exactly goes to the server?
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
print("One call, opened. Script and server talk in JSON-RPC, the message format under MCP.")
print("Here each message is one line of JSON on stdin or stdout.")
print("REQUEST (exactly what goes to the server, wrapped to fit):")
show(req)
print("  method: tools/call  |  tool: read_order  |  order_no: 7")
print("  shop_key: the secret itself, written as plain text inside the request")
print("REPLY (exactly what the server sends back, wrapped to fit):")
show(rep)
print("  result: " + rep["result"]["content"][0]["text"].split(", customer ")[0])
PY
