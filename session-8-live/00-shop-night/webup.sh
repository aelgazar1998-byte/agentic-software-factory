# webup.sh -- start one shop app on a port of 127.0.0.1, or report that this
# machine does not allow it. Sourced by steps 5 to 8. It sets:
#   PORT    the port the app was started on ("" when nothing was started)
#   WEB_UP  1 when the app answers on its port, 0 when this machine refuses it
web_stop() {
  if [ -f app.pid ]; then
    cut -d' ' -f1 app.pid > app.port    # the next release takes this same port
    kill "$(cut -d' ' -f2 app.pid)" 2>/dev/null
    sleep 0.4
    rm -f app.pid
  fi
  return 0
}
web_up() { [ -f app.pid ] && kill -0 "$(cut -d' ' -f2 app.pid)" 2>/dev/null; }
web_start() {  # web_start APP LOG [VAR=value ...]
  WEB_UP=0; PORT=""
  local app="$1" log="$2" old="" code pid i; shift 2
  [ -f app.port ] && read -r old < app.port
  PORT=$(python3 web.py port "$old" 2>/dev/null)
  case "$PORT" in ""|0) PORT=""; return 0;; esac
  env "$@" python3 "$app" "$PORT" >> "$log" 2>&1 &
  pid=$!
  disown "$pid" 2>/dev/null   # so the shell prints no "Terminated" line when the app is stopped
  echo "$PORT $pid" > app.pid
  # the page is up when it answers /health with any http code (app_v2 answers 500)
  for i in $(seq 1 24); do
    web_up || { PORT=""; return 0; }
    code=$(python3 web.py get "$PORT" /health 2>/dev/null | head -1)
    case "$code" in ""|0) sleep 0.25;; *) WEB_UP=1; return 0;; esac
  done
  web_stop
  PORT=""
  return 0
}
