#!/bin/bash
# 0-start.sh -- clean start: fresh copy of the shop files, old answers removed
cd "$(dirname "$0")" || exit 1
rm -rf docs answer_alone.txt answer.txt answer_new.txt answer_missing.txt
cp -R docs_original docs
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI: ready"; else echo "AI: MISSING, install Claude Code first"; fi
echo "Files: clean"
