#!/bin/bash
# 7-down.sh -- the AI is down: 3 real failed tries, then the second model takes the message
cd "$(dirname "$0")" || exit 1
source ./ai.sh
python3 down7.py tries
p=$(python3 lib.py prompt 12)
# one try of 45 seconds at most: a backup that is not there must not freeze the room
AI_BACKUP=1 AI_TRIES=1 AI_SECONDS=45 ai_json "$p" 2>/dev/null | python3 down7.py done
