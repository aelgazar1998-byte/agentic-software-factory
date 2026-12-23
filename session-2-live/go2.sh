#!/bin/bash
# go2.sh -- the shop answers from its own files (RAG). You only press Enter. To start from step 5: bash go2.sh 5
main() {
cd "$(dirname "$0")/08-shop-answers" || exit 1
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The customer's question" "The AI answers without our files" "Our files" "Cut the files into chunks" "Search" "The AI answers from our chunks" "Check the answers" "The owner changes the policy" "A question that is not in our files")
files=("" 1-question 2-alone 3-files 4-chunks 5-search 6-grounded 7-check 8-change 9-missing)
first=${1:-1}
clear
if [ "$first" = 1 ] || [ ! -d docs ]; then bash 0-start.sh | head -1
elif [ "$first" -le 8 ]; then rm -rf docs; cp -R docs_original docs; fi
for i in 1 2 3 4 5 6 7 8 9; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 9: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash ~/session-2-live/go2.sh$N"
}
main "$@"; exit
