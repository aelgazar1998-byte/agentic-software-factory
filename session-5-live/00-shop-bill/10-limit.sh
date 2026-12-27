#!/bin/bash
# 10-limit.sh -- a limit on money: the same 12 messages, the AI stops in time
cd "$(dirname "$0")" || exit 1
mkdir -p out
source ./ai.sh
[ -f out/step3.json ] || { echo "(first running step 3, wait...)"; bash 3-all-ai.sh >/dev/null 2>&1; }
rm -f out/raw10_*.txt out/for_person.txt
limit=$(python3 limit10.py limit)
for k in $(python3 lib.py ids); do
  python3 limit10.py spent "$limit" >/dev/null 2>&1 && break
  p=$(python3 lib.py prompt "$k")
  ai_json "$p" > "out/raw10_$k.txt" 2>/dev/null
  # no answer: stop here. Asking the other messages would only wait for the same silence.
  [ -n "$(python3 lib.py text < "out/raw10_$k.txt")" ] || break
done
python3 limit10.py report "$limit"
