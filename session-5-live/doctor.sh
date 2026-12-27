#!/usr/bin/env bash
# doctor.sh -- what the story needs. One line per need, READY at the end when all is there.
ok=1
if [ -x "$HOME/tools/claude-glm" ]; then
  echo "AI runner claude-glm: OK"
  command -v claude >/dev/null 2>&1 && echo "backup AI for step 7: plain claude (needs its own sign-in)"
elif command -v claude >/dev/null 2>&1; then
  echo "AI runner claude: OK"
else
  echo "AI runner: MISSING (install Claude Code; AI steps will say no answer)"; ok=0
fi
command -v python3 >/dev/null 2>&1 && echo "python3: OK" || { echo "python3: MISSING"; ok=0; }
command -v bash >/dev/null 2>&1 && echo "bash: OK" || { echo "bash: MISSING"; ok=0; }
d="$(dirname "$0")/00-shop-bill"
[ -f "$d/messages.json" ] && echo "messages: OK (12, labels included)" || { echo "messages: MISSING"; ok=0; }
[ -f "$d/prices.json" ] && echo "prices: OK (per million tokens)" || { echo "prices: MISSING"; ok=0; }
[ $ok -eq 1 ] && echo "READY" || echo "NOT READY"
exit 0
