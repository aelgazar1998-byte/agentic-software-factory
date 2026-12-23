#!/bin/bash
# 2-ask.sh -- the AI interviews the client, one question at a time, then writes brief.txt
main() {
cd "$(dirname "$0")" || exit 1
source ./ai.sh
rm -f brief.txt
trap '[ -t 0 ] && stty echo' EXIT

think() {  # call the AI; keys pressed while it works are ignored
  echo "(the AI is thinking, wait about 10 seconds...)"
  echo
  [ -t 0 ] && stty -echo
  ai "$@"
  if [ -t 0 ]; then while read -r -t 1 _; do :; done; stty echo; fi
}

echo "The AI is reading the client message."
think -p "$(cat ask_prompt.txt)"
for turn in 1 2 3 4 5; do
  [ -s brief.txt ] && break
  echo
  printf "YOUR TURN. Type ok, or only press Enter: "; read -r answer
  think -c -p "${answer:-ok}"
done
echo
if [ -s brief.txt ]; then echo "DONE. The AI wrote brief.txt"
else cp brief_ready.txt brief.txt; echo "The AI did not finish. Using a ready brief from an earlier run."; fi
}
main; exit
