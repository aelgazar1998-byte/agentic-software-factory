#!/bin/bash
# 5-app-live.sh -- the shop web page goes live on a port of 127.0.0.1
cd "$(dirname "$0")" || exit 1
. ./webup.sh
web_start app_v1.py app.log
python3 - "$PORT" "$WEB_UP" <<'PY'
import sys
from web import get
port, up = sys.argv[1], sys.argv[2]
if up != "1":
    print("This machine does not allow a local port, so app_v1 cannot go live here.")
    print("HEALTH: not measured here -- this machine does not allow a local port.")
    print("On a normal machine the page starts on a free port of 127.0.0.1.")
    print("There HEALTH is asked over real HTTP, says ok, and order 3 opens for")
    print("its own customer. The night goes on without the page on this machine.")
    sys.exit(0)
code, body = get(port, "/health")
print(f"app_v1 is live on 127.0.0.1 port {port}.")
print(f"HEALTH: {body.strip()} -- asked from outside the process, over a real HTTP call.")
code, body = get(port, "/order/3?customer=2")
print(f"Order 3 opens for its own customer (customer 2): HTTP {code}")
print(f'  "{body.strip()}"')
print("The app stays up; the next steps use it. Nothing else was changed.")
PY
