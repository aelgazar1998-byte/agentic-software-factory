#!/bin/bash
# 6-judge.sh -- step 6: the real AI as judge on 6 answers, beside the code check's verdict.
cd "$(dirname "$0")" || exit 1
python3 lib.py judge
