#!/bin/bash
# go.sh -- the whole night story of the shop. You only press Enter. To start at step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-shop-night" || exit 1
trap '[ -t 0 ] && stty echo
if [ -f app.pid ]; then kill "$(cut -d" " -f2 app.pid)" 2>/dev/null; fi
true' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("The jobs wait" "The worker dies" "It continues" "The approval screen" "The app is live" \
"Another customer's order" "A bad release" "Back to the good one" "A backup that was tried" "The lights go off")
files=(1-jobs 2-worker-dies 3-continue 4-approval 5-app-live 6-owner-check 7-bad-release 8-rollback 9-backup 10-night-run)
first=${1:-1}
case "$first" in ''|*[!0-9]*) first=1;; esac
[ "$first" -lt 1 ] && first=1; [ "$first" -gt 10 ] && first=10
[ -t 1 ] && clear
if [ "$first" = 1 ]; then bash 0-start.sh | head -3
else
  echo "(running the earlier steps silently first, this can take a minute or two...)"
  bash 0-start.sh >/dev/null
  for i in 1 2 3 4 5 6 7 8 9 10; do
    [ "$i" -ge "$first" ] && break
    bash "${files[$((i-1))]}.sh" >/dev/null 2>&1 </dev/null
  done
fi
for i in $(seq "$first" 10); do
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 10: ${names[$((i-1))]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  case "${files[$((i-1))]}" in
    2-worker-dies) echo "(job 2 asks the AI before job 4 starts, this can take a minute...)"; echo;;
    3-continue) echo "(the AI is working, wait about a minute...)"; echo;;
  esac
  bash "${files[$((i-1))]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash go.sh$N"
}
main "$@"; exit
