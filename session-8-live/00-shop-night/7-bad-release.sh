#!/bin/bash
# 7-bad-release.sh -- app_v2 goes live on the same port and every page fails
cd "$(dirname "$0")" || exit 1
. ./webup.sh
web_stop
web_start app_v2.py app.log
python3 - "$PORT" "$WEB_UP" <<'PY'
import datetime, sys, time
from web import get
port, up = sys.argv[1], sys.argv[2]
if up != "1":
    print("This machine does not allow a local port, so app_v2 cannot go live here.")
    print("On a normal machine the new release takes the same port and every /health")
    print("call fails, again and again, so an alarm is raised with its time.")
    print("No alarm and no times are written on this machine, because app_v2 never ran.")
    sys.exit(0)
release = time.time()   # the moment the bad release started to serve
fails = 0
for _ in range(10):
    time.sleep(0.4)
    code, _body = get(port, "/health")
    fails += code != 200
at = datetime.datetime.now()
with open("alarm.txt", "w") as f:
    f.write(f"{release:.0f}\n{at.replace(microsecond=0).timestamp():.0f}\n{at:%Y-%m-%d %H:%M:%S}\n")
print(f"app_v2 was released on the same port. {fails} health checks in a row failed.")
print(f"ALARM at {at:%H:%M:%S} -- /health fails on the new release (app_v2).")
print("The release time and the alarm time are saved on disk for the next step.")
PY
