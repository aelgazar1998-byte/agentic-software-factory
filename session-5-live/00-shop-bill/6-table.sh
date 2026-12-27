#!/bin/bash
# 6-table.sh -- the number that matters: two ways side by side, computed from steps 3 and 5
cd "$(dirname "$0")" || exit 1
[ -f out/step3.json ] && [ -f out/step5.json ] || echo "(first running the AI steps this table needs, wait...)"
[ -f out/step3.json ] || bash 3-all-ai.sh >/dev/null 2>&1
[ -f out/step5.json ] || bash 5-rest-ai.sh >/dev/null 2>&1
python3 table6.py
