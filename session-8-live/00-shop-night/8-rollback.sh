#!/bin/bash
# 8-rollback.sh -- back to the good release: one Enter in go.sh starts it
cd "$(dirname "$0")" || exit 1
. ./webup.sh
T0=$(python3 -c 'import time; print(time.time())')   # the Enter was just pressed
web_stop
web_start app_v1.py app.log OWNER_CHECK=1
python3 - "$PORT" "$WEB_UP" "$T0" <<'PY'
import os, sys, time
from web import get
port, up, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
if up != "1":
    print("The page did not start on a local port here, so the rollback cannot run.")
    print("Rollback means: return to the last version that worked.")
    print("On a normal machine one Enter starts app_v1 again, /health says ok, and the")
    print("screen counts the seconds during which the page was broken.")
else:
    ok_at = 0.0
    for _ in range(40):
        code, body = get(port, "/health")
        if code == 200 and body.strip() == "ok":
            ok_at = time.time()
            break
        time.sleep(0.25)
    if not ok_at:
        print("HEALTH: app_v1 did not say ok in time; this rollback needs a person.")
    else:
        print(f"Rollback: one Enter, and the script put app_v1 back on port {port}.")
        print("Rollback means: return to the last version that worked.")
        print(f"HEALTH: ok again. The switch itself took {ok_at - t0:.1f} seconds.")
        if os.path.exists("alarm.txt"):
            with open("alarm.txt") as f:
                release, alarm = float(f.readline()), float(f.readline())
            print(f"The page was broken for {ok_at - release:.0f} seconds, from the release of app_v2")
            print("to this first ok. The wait before Enter is inside that number.")
            print(f"Seconds from the ALARM to the first ok: {ok_at - alarm:.0f}.")
        else:
            print("No ALARM was written, so there is no broken time to count.")
print("The app is stopped. The night continues with the backup drill.")
PY
web_stop
