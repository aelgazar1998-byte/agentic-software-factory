#!/bin/bash
# 5-build.sh -- the AI builds the page from the brief
cd "$(dirname "$0")" || exit 1
source ./ai.sh
[ -s brief.txt ] || { echo "No brief.txt yet. Run: bash 2-ask.sh"; exit 1; }
echo "The AI is building the page. It takes about one or two minutes..."
start=$(date +%s)
AI_SECONDS=240
ai -p "Do this task in the current folder.
$(cat brief.txt)
Rules: one file, index.html, all CSS inside it, no pictures from the internet, a clean modern design for a kitchen shop. Write the price, the words Order Now and the words free delivery as plain text on the page. Use only facts from the task: no reviews, no ratings, no customer numbers, no old price, no guarantees, no delivery times, no brand name. The price is the only dollar amount on the page. Keep it short: a top section, what the set is for, and a last section with the button. English only. Do not touch any other file. When it is finished, reply with one line only: I am done."
echo "($(( $(date +%s) - start )) seconds)"
