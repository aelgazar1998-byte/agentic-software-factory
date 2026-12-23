#!/bin/bash
# 2-ask.sh -- the AI interviews the client, one question at a time, then writes brief.txt
cd "$(dirname "$0")" || exit 1
source ./ai.sh
echo "The AI is reading the client message..."
echo
ai -p "$(cat ask_prompt.txt)"
for turn in 1 2 3 4 5; do
  [ -s brief.txt ] && break
  echo
  printf "YOU: "; read -r answer
  echo
  ai -c -p "$answer"
done
echo
if [ -s brief.txt ]; then echo "DONE. The AI wrote brief.txt"
else cp brief_ready.txt brief.txt; echo "The AI did not finish. Using a ready brief from an earlier run."; fi
