#!/bin/bash
# 8-rollback.sh -- back to the good release, without a person
cd "$(dirname "$0")" || exit 1
. ./webup.sh
web_stop
web_start app_v1.py app.log OWNER_CHECK=1
python3 - "$PORT" "$WEB_UP" <<'PY'
import sys, time
from web import get
port, up = sys.argv[1], sys.argv[2]
if up != "1":
    print("This machine does not allow a local port, so the rollback cannot run here.")
    print("Rollback means: return to the last version that worked. No person needed.")
    print("On a normal machine the scripts start app_v1 again, /health says ok, and the")
    print("screen counts the seconds during which customers saw the errors.")
else:
    with open("alarm.txt") as f:
        release, alarm = float(f.readline()), float(f.readline())
    ok_at = 0.0
    for _ in range(40):
        code, body = get(port, "/health")
        if code == 200 and body.strip() == "ok":
            ok_at = time.time()
            break
        time.sleep(0.25)
    print("Rollback: the scripts went back to the last good release (app_v1) by themselves.")
    print("Rollback means: return to the last version that worked. No person needed.")
    if ok_at:
        print("HEALTH: ok again.")
        print(f"Customers saw errors for {round(ok_at - release)} seconds, "
              f"from the release of app_v2 to this first ok.")
        print(f"That is {round(ok_at - alarm)} seconds after the ALARM was raised.")
    else:
        print("HEALTH: app_v1 did not say ok in time; this rollback needs a person.")
print("The app is stopped. The night continues with the backup drill.")
PY
web_stop
