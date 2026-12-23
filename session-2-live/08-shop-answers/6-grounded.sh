#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ./common.sh
echo "Same question. Now the AI gets ONLY the 3 chunks we found."
echo "Rules: name the file. Missing answer: say \"not in our files\"."
ask_with_notes answer.txt question.txt
