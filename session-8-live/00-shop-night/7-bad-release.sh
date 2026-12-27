#!/bin/bash
# 7-bad-release.sh -- app_v2 takes app_v1's port and every page fails
cd "$(dirname "$0")" || exit 1
. ./webup.sh
rm -f alarm.txt
web_stop
WAS=$(cat app.port 2>/dev/null)
web_start app_v2.py app.log
python3 - "$PORT" "$WEB_UP" "$WAS" <<'PY'
import datetime, sys, time
from web import get
port, up, was = sys.argv[1], sys.argv[2], sys.argv[3]
if up != "1":
    print("The page did not start on a local port here, so app_v2 is not live.")
    print("On a normal machine the new release takes the same port and every /health")
    print("call fails, again and again, so an alarm is raised with its time.")
    print("No alarm and no times are written here, because app_v2 never ran.")
    sys.exit(0)
release = time.time()   # the moment the bad release started to serve
fails = 0
for _ in range(10):
    time.sleep(0.4)
    code, _body = get(port, "/health")
    fails += code != 200
at = datetime.datetime.now()
same = ", the same port" if port == was else ""
print(f"app_v2 took the place of app_v1 on port {port}{same}.")
print(f"{fails} of 10 health checks failed.")
if fails >= 3:      # the alarm rule
    with open("alarm.txt", "w") as f:
        f.write(f"{release:.3f}\n{at.timestamp():.3f}\n{at:%Y-%m-%d %H:%M:%S}\n")
    print(f"ALARM at {at:%H:%M:%S} -- rule: 3 or more of 10 /health checks fail (app_v2).")
    print("The release time and the alarm time are saved on disk for the next step.")
else:
    print("No alarm: the rule is 3 or more failed checks out of 10.")
PY
