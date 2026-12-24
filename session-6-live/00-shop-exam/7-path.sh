#!/bin/bash
# 7-path.sh -- step 7: right answer, wrong path. The path check fails the run that deleted a file.
cd "$(dirname "$0")" || exit 1
python3 lib.py path
