#!/bin/bash
# 2-one-bill.sh -- one message, one bill: the real cost of one AI call
cd "$(dirname "$0")" || exit 1
mkdir -p out
source ./ai.sh
p=$(python3 lib.py prompt 1)
ai_json "$p" > out/raw2.txt 2>/dev/null
python3 bill2.py
