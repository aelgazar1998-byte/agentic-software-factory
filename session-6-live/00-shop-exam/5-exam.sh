#!/bin/bash
# 5-exam.sh -- step 5: both prompts take the exam, scores computed by code.
cd "$(dirname "$0")" || exit 1
python3 lib.py exam
