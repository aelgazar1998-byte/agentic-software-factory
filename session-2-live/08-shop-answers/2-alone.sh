#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ./common.sh
echo "The AI gets the question only. It does NOT get our files."
ask answer_alone.txt "You are the support agent of a kitchen shop. Give the customer a direct, confident answer with a figure, in at most 3 short sentences of plain English, with no formatting. All money is in US dollars, written with $. Do not ask questions back and do not give examples." "$(cat question.txt)"
