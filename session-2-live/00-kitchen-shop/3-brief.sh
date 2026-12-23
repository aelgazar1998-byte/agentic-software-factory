#!/bin/bash
# 3-brief.sh -- show the brief the AI wrote from the answers
cd "$(dirname "$0")" || exit 1
[ -s brief.txt ] || { echo "No brief.txt yet. Run: bash 2-ask.sh"; exit 1; }
echo "THE BRIEF"
echo
cat brief.txt
echo
