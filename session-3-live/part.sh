#!/bin/bash
# part.sh -- the practical of one part of Session 3. You only press Enter.
#   bash part.sh 1   the agent loop          bash part.sh 2   a team of workers
#   bash part.sh 3   the shape of an answer  bash part.sh 4   read only
#   bash part.sh 5   one meaning
# The whole shop story at the end is: bash go.sh
main() {
cd "$(dirname "$0")" || exit 1
B=$'\033[1;33m'; G=$'\033[1;36m'; N=$'\033[0m'
trap '[ -t 0 ] && stty echo' EXIT
part=$1
case "$part" in
1) dir=01-agent-loop; steps=(
   "The files the agent may read|ls data; head -4 data/orders.csv"
   "One question, three turns|python3 agent.py 'what is the total paid amount?' --model 'python3 offline_model.py'"
   "A model that never answers|python3 agent.py q --model 'python3 stuck_model.py' --max-turns 3; echo \"exit code: \$?\"");;
2) dir=04-team; steps=(
   "Two workers, one file|python3 team.py --mode shared"
   "Two workers, two files, two handoffs|python3 team.py --mode owned"
   "What a handoff looks like|cat out/handoff_1.json; echo");;
3) dir=03-schema; steps=(
   "Right shape, right number|cat good.json; echo; python3 check_answer.py good.json"
   "A key is missing|cat bad_shape.json; echo; python3 check_answer.py bad_shape.json"
   "Right shape, wrong number|cat wrong_fact.json; echo; python3 check_answer.py wrong_fact.json");;
4) dir=02-read-only; steps=(
   "Start the database|bash up.sh"
   "The agent reads|bash ask.sh 'select count(*) from orders'"
   "The agent tries to delete|bash ask.sh 'delete from orders'"
   "Still there?|bash ask.sh 'select count(*) from orders'");;
5) dir=05-one-meaning; steps=(
   "Start the database|bash up.sh"
   "Three guesses of one word|bash guess.sh"
   "Who wrote the meaning|cat metrics.json; echo"
   "Three questions, one meaning|bash three.sh");;
*) sed -n 2,6p "$0"; exit 1;;
esac
cd "$dir" || exit 1
clear
i=0; n=${#steps[@]}
for s in "${steps[@]}"; do
  i=$((i+1))
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; fi
  echo; printf '%s' "$B>>> NEXT: STEP $i of $n: ${s%%|*}.  Press Enter $N"; read -r _; echo
  echo "$G\$ ${s#*|}$N"
  eval "${s#*|}"
done
echo; echo "$B>>> PART $part IS DONE. Back to the board.$N"
}
main "$@"; exit
