#!/bin/bash
# go.sh -- the whole small-model story. You only press Enter. To start at step 5: bash go.sh 5
main() {
cd "$(dirname "$0")/00-shop-small-model" || exit 1
[ -f env.local ] && { . ./env.local; export ASF_VENV; }
[ -t 0 ] || export FAST="${FAST:-1}"
trap '[ -t 0 ] && stty echo' EXIT
B=$'\033[1;33m'; N=$'\033[0m'
names=("" "The job" "The small model before shop training" "A better prompt first" "The training set"
       "Bad data" "Train" "What was added" "The same exam" "A question outside the job" "The decision")
files=("" 1-the-job 2-model-before 3-better-prompt 4-the-data 5-bad-data 6-train 7-what-changed
       8-same-exam 9-outside 10-decision)
first=${1:-1}
case "$first" in ''|*[!0-9]*) first=1 ;; esac
[ "$first" -lt 1 ] && first=1
[ "$first" -gt 10 ] && first=10
[ -n "${TERM:-}" ] && clear
if [ "$first" = 1 ]; then
  s=$(bash 0-start.sh)
  printf '%s\n' "$s" | head -2
else
  bash 0-start.sh >/dev/null
  # Steps 2, 3 and 8 write the scores that later steps read, so run the earlier ones.
  if [ "$first" -gt 2 ]; then
    echo "Running the earlier exams first, to get their numbers. Wait a bit..."
    for i in 2 3 8; do
      [ "$i" -lt "$first" ] && bash "${files[$i]}.sh" >/dev/null
    done
  fi
fi
for i in 1 2 3 4 5 6 7 8 9 10; do
  [ "$i" -lt "$first" ] && continue
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
  echo
  printf '%s' "$B>>> NEXT: STEP $i of 10: ${names[$i]}.  Press Enter $N"; read -r _
  echo
  [ -t 0 ] && stty -echo
  case "${files[$i]}" in
    2-model-before|3-better-prompt|8-same-exam) echo "(the model is working, wait a bit...)"; echo ;;
  esac
  bash "${files[$i]}.sh"
  [ -t 0 ] && stty echo
done
echo
echo "$B>>> THE END. To run it again: bash go.sh$N"
}
main "$@"; exit
