#!/bin/bash
# 7-down.sh -- the AI is down: 3 real failed tries, then the second model finishes the message
cd "$(dirname "$0")" || exit 1
source ./ai.sh
python3 down7.py tries
p=$(python3 lib.py prompt 12)
a=$(ai_json "$p" 2>/dev/null | python3 lib.py text 2>/dev/null)
python3 down7.py done "$a"
