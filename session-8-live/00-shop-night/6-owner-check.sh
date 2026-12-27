#!/bin/bash
# 6-owner-check.sh -- customer 1 asks to open order 3, which belongs to customer 2
cd "$(dirname "$0")" || exit 1
. ./webup.sh
web_stop                      # the page of step 5 ran without the owner check
web_start app_v1.py app.log   # try 1: the app checks the login only
python3 - "$PORT" "$WEB_UP" <<'PY'
import sys
from web import get, token_of
port, up = sys.argv[1], sys.argv[2]
print("Customer 1 is logged in and asks for order 3, which belongs to customer 2.")
if up != "1":
    print("The page did not start on a local port here, so the two tries cannot run.")
    print("On a normal machine try 1 has no owner check: the app knows who is asking,")
    print("but it still shows order 3 to customer 1. Try 2 turns the owner check on,")
    print("and the very same request is answered with REFUSED.")
    sys.exit(0)
code, body = get(port, "/order/3", token_of(1))
print(f"Try 1, the app checks the login only: HTTP {code}.")
print(f'  Customer 1 saw: "{body.strip()}"')
print("The app knew WHO is asking, but never asked if THIS customer may see THIS order.")
PY
[ "$WEB_UP" = 1 ] || exit 0
web_stop
web_start app_v1.py app.log OWNER_CHECK=1   # try 2: the owner check is on
python3 - "$PORT" <<'PY'
import sys
from web import get, token_of
port = sys.argv[1]
code, body = get(port, "/order/3", token_of(1))
print("Try 2, the owner check is on. Same request, same login:")
print(f"  HTTP {code}: {body.strip()}")
code, _body = get(port, "/order/3?customer=2", token_of(1))
print(f"Writing ?customer=2 into the address changes nothing: HTTP {code}.")
code, _body = get(port, "/order/3?customer=2")
print(f"The same address with no login at all: HTTP {code}.")
PY
