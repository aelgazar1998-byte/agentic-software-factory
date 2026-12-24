#!/bin/bash
# go.sh -- the whole shop bill story. You only press Enter. To start from step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-shop-bill" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The work" "One message, one bill" "All 12 with the AI" "A free rule first" "The AI only for the rest" "The number that matters" "The AI is down" "Not every error needs a retry" "The same refund twice" "A limit on money")
files=("" 1-work 2-one-bill 3-all-ai 4-rule 5-rest-ai 6-table 7-down 8-errors 9-twice 10-limit)
first=${1:-1}
clear 2>/dev/null
bash 0-start.sh 2>/dev/null | head -2
for i in 1 2 3 4 5 6 7 8 9 10; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 10: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  case "${files[$i]}" in
    3-all-ai) echo "(the AI is working, wait about 20 seconds...)"; echo;;
    5-rest-ai) echo "(the AI is working, wait a few seconds...)"; echo;;
    10-limit) echo "(the AI is working, this can take about a minute...)"; echo;;
  esac
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash go.sh$N"
}
main "$@"; exit
