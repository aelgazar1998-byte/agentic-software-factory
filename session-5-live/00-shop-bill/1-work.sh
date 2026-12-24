#!/bin/bash
# 1-work.sh -- the work: the 12 messages that came in this morning
cd "$(dirname "$0")" || exit 1
python3 show1.py
