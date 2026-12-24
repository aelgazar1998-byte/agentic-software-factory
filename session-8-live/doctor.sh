#!/usr/bin/env bash
# doctor.sh -- what the night story needs. One line per need, then READY or NOT READY.
ok=1
have() { command -v "$1" >/dev/null 2>&1; }
for t in bash python3; do
  if have "$t"; then echo "$t OK -- runs the story and the numbers"
  else echo "$t MISSING -- the story cannot run"; ok=0; fi
done
if [ -x "$HOME/tools/claude-glm" ] || have claude; then
  echo "AI runner OK -- jobs 2 and 5 call the real AI"
else
  echo "AI runner MISSING -- the 2 AI jobs fall back to script replies, the story still runs"
fi
if python3 -c "import sqlite3" 2>/dev/null; then
  echo "sqlite3 OK -- the factory database"
else
  echo "sqlite3 MISSING -- the story cannot run"; ok=0
fi
if [ "$ok" = 1 ]; then echo "READY"; else echo "NOT READY"; fi
exit 0
