#!/bin/bash
# 9-trace.sh -- step 9: one failed answer, its trace shows the policy was never opened.
cd "$(dirname "$0")" || exit 1
python3 lib.py trace
