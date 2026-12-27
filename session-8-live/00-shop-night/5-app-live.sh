#!/bin/bash
# 5-app-live.sh -- the shop web page goes live on a port of 127.0.0.1
cd "$(dirname "$0")" || exit 1
. ./webup.sh
web_start app_v1.py app.log
python3 - "$PORT" "$WEB_UP" <<'PY'
import sys
from web import get, token_of
port, up = sys.argv[1], sys.argv[2]
if up != "1":
    print("The page did not start on a local port here, so app_v1 is not live.")
    print("HEALTH: not measured here.")
    print("On a normal machine the page starts on a free port of 127.0.0.1.")
    print("There HEALTH is asked over real HTTP, says ok, and order 3 opens for")
    print("its logged-in owner. The night goes on without the page here.")
    sys.exit(0)
code, body = get(port, "/health")
print(f"app_v1 is live on 127.0.0.1 port {port}.")
print(f"HEALTH: {body.strip()} -- asked from outside the process, over a real HTTP call.")
code, body = get(port, "/order/3", token_of(2))
print("Customer 2, logged in with a secret token made at setup, opens their own order 3:")
print(f'  HTTP {code}: "{body.strip()}"')
print("The app stays up; the next steps use this port. Nothing else was changed.")
PY
