#!/bin/bash
# 0-start.sh -- clean start: removes what an earlier run made
cd "$(dirname "$0")" || exit 1
rm -f brief.txt index.html
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI: ready"; else echo "AI: MISSING, install Claude Code first"; fi
echo "Folder: clean"
echo "Start with: bash 1-client.sh"
