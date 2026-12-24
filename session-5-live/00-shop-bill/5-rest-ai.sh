#!/bin/bash
# 5-rest-ai.sh -- the AI only for the rest: the not sure messages, all calls at once
cd "$(dirname "$0")" || exit 1
mkdir -p out
source ./ai.sh
python3 rule4.py json
n=0
for k in $(python3 rule4.py notsure); do
  p=$(python3 lib.py prompt "$k")
  ai_json "$p" > "out/raw5_$k.txt" 2>/dev/null &
  n=$((n + 1)); [ $((n % 4)) -eq 0 ] && wait
done
wait
python3 grade5.py
