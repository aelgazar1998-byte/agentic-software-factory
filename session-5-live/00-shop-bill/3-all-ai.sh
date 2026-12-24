#!/bin/bash
# 3-all-ai.sh -- all 12 messages with the AI, at most 4 calls at the same time
cd "$(dirname "$0")" || exit 1
mkdir -p out
source ./ai.sh
n=0
for k in $(python3 lib.py ids); do
  p=$(python3 lib.py prompt "$k")
  ai_json "$p" > "out/raw3_$k.txt" 2>/dev/null &
  n=$((n + 1)); [ $((n % 4)) -eq 0 ] && wait
done
wait
python3 grade3.py
