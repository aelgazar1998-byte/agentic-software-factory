#!/bin/bash
# 1-tools.sh -- the assistant introduces itself to the shop server and asks for its tools
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import json, subprocess, sys
def rpc(req):
    p = subprocess.run([sys.executable, "shop_server.py"], input=json.dumps(req) + "\n",
                       capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])
rpc({"jsonrpc": "2.0", "id": 0, "method": "initialize"})
tools = rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]
print("The shop gives its AI assistant tools. The assistant asks the server: what do I have?")
print("(MCP: Model Context Protocol - how an assistant talks to a server that holds tools.)")
print(f"The server answers: {len(tools)} tools.")
for t in tools:
    print(f"  {t['name']:12} {t['description']}")
print("The shop key (a password the server asks for on every call) sits in the assistant's")
print("own folder: assistant/assistant_key.txt. Any code that runs as the assistant can read")
print("it. Remember this file. It matters in step 4.")
print("(Here our scripts play the assistant's program. The AI is asked in steps 3 and 8.)")
PY
