#!/bin/bash
# 0-start.sh -- clean start: fresh out folder, so every run plays the same story
cd "$(dirname "$0")" || exit 1
rm -rf out
mkdir -p out
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI runner: found"; else echo "AI runner: MISSING, install Claude Code first"; fi
python3 -c "import json; m = json.load(open('messages.json')); print('Messages: ready,', len(m), 'messages, labels included')"
python3 -c "import json; p = json.load(open('prices.json')); print('Prices: ready (input, cached input, output per million)')"
