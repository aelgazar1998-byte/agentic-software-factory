#!/bin/bash
# go.sh -- the whole shop report story. You only press Enter. To start from step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-shop-report" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The owner's question" "The orders" "Ask the AI" "One word, three numbers" "Write the rule" "Check the old answer" "Ask the AI again" "Check the new answer" "Someone changes the number" "Who catches it" "Try to delete the orders")
files=("" 1-owner 2-orders 3-ask 4-three 5-rule 6-check 3-ask 6-check 7-break 6-check 8-delete)
first=${1:-1}
clear
[ "$first" = 1 ] && bash 0-start.sh | head -2
for i in 1 2 3 4 5 6 7 8 9 10 11; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 11: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  case "${files[$i]}" in 3-ask) echo "(the AI is working, wait about 30 seconds...)"; echo;; esac
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash ~/session-3-live/go.sh$N"
}
main "$@"; exit
