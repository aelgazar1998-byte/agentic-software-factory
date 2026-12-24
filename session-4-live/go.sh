#!/bin/bash
# go.sh -- the whole shop-door story, session 4. You only press Enter. Start at step 5: bash go.sh 5
main() {
cd "$(dirname "$0")" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The assistant and its tools" "A letter arrives" "Ask the AI" "What if it obeys once" \
  "Open one request" "Put one door in front" "The same attack again" "Normal work still works" \
  "Look for the key" "Read the log")
files=("" 1-tools 2-letter 3-ai 4-obey 5-jsonrpc 6-door 7-attack 8-normal 9-key 10-log)
first=${1:-1}
clear >/dev/null 2>&1 || :
bash 0-start.sh
for i in 1 2 3 4 5 6 7 8 9 10; do
  if [ "$i" -lt "$first" ]; then RECORDED_ONLY=1 bash "${files[$i]}.sh" >/dev/null 2>&1; continue; fi
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 10: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  case "${files[$i]}" in 3-ai|8-normal) echo "(the AI is working, wait up to 60 seconds...)"; echo;; esac
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash go.sh$N"
}
main "$@"; exit
