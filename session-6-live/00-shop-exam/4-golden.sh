#!/bin/bash
# 4-golden.sh -- step 4: the exam and its golden set, open vs locked.
cd "$(dirname "$0")" || exit 1
python3 lib.py golden
