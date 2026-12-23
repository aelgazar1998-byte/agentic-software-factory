#!/bin/bash
# go.sh -- the whole kitchen shop story. You only press Enter. To start from step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-kitchen-shop" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The client's message" "The AI asks 3 questions" "The brief" "Check before the work" "The AI builds the page" "Check after the work" "Open the page" "Someone breaks the price" "Who catches it?")
files=("" 1-client 2-ask 3-brief 4-check 5-build 4-check 6-open 7-break 4-check)
first=${1:-1}
clear
[ "$first" = 1 ] && bash 0-start.sh | head -2
for i in 1 2 3 4 5 6 7 8 9; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 9: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && [ "$i" != 2 ] && stty -echo
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash ~/session-2-live/go.sh$N"
}
main "$@"; exit
