#!/bin/bash
# 7-check.sh -- code reads each answer. No AI here.
cd "$(dirname "$0")" || exit 1
line() { if [ "$1" = 0 ]; then echo "  YES   $2"; else echo "  NO    $2"; bad=1; fi; }
check() {  # check <answer file>
  bad=0
  [ -s "$1" ] || { echo "  No answer yet. Run the earlier steps first."; return; }
  file=$(grep -oE '[a-z0-9-]+\.txt' "$1" | head -1)
  grep -qE '\$4([^0-9.]|\.[^0-9]|\.?$)' "$1"; line $? 'the answer says $4'
  [ -n "$file" ] && [ -f "docs/$file" ]; line $? "it names a real file: ${file:-none}"
  [ -n "$file" ] && grep -qF '$4 ' "docs/$file" 2>/dev/null; line $? 'that file really has the $4 line'
  if [ $bad = 0 ]; then echo "  RESULT: PASS"; else echo "  RESULT: FAIL"; fi
}
echo "CHECK 1: the answer WITHOUT our files (step 2)"
check answer_alone.txt
echo
echo "CHECK 2: the answer WITH our files (step 6)"
check answer.txt
