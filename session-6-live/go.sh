#!/bin/bash
# go.sh -- the prompt exam story. You only press Enter. To start from step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-shop-exam" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "It looks better" "Read the failures" "Name the causes" "The golden set" "Both prompts take the exam" "The AI judge" "Right answer, wrong path" "The gate" "The trace tells why" "Next month: drift")
files=("" 1-nicer 2-failures 3-causes 4-golden 5-exam 6-judge 7-path 8-gate 9-trace 10-drift)
first=${1:-1}
clear 2>/dev/null
if [ "$first" = 1 ]; then bash 0-start.sh; else bash 0-start.sh >/dev/null; fi
for i in 1 2 3 4 5 6 7 8 9 10; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 10: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo ">>> THE END. To run it again: bash go.sh"
}
main "$@"; exit
