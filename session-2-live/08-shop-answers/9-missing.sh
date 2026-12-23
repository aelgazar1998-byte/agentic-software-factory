#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ./common.sh
echo "A NEW QUESTION:"
fold -s -w 72 question_missing.txt
echo
echo "Search finds the closest chunks:"
python3 rag.py search question_missing.txt | grep -oE '\[[a-z0-9-]+\.txt\]' | tr '\n' ' '
echo
ask_with_notes answer_missing.txt question_missing.txt
